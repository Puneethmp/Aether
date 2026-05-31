"""TTS benchmark — Kokoro (primary), MeloTTS (emergency), ElevenLabs (reference).

Measures RTF, runtime, memory, automated audio quality, long-form stability, and
cost. Each engine is optional: if its library/key is absent, that engine is
skipped (recorded as 'skipped'), so the harness runs with whatever is installed.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable

import psutil

from harness import cost
from harness.config import BenchConfig, load_yaml
from harness.gpu import GpuSampler
from harness.metrics import AudioResult
from harness.quality import analyze_audio
from harness.runner import run_cases


def _load_scripts(prompt_file: Path) -> list[dict[str, Any]]:
    spec = load_yaml(prompt_file)
    return spec["scripts"]  # [{id, text, long_form: bool}]


def _kokoro_synth() -> Callable[[str, Path], tuple[float, float]] | None:
    try:
        from kokoro import KPipeline  # type: ignore
        import soundfile as sf
        import numpy as np

        pipe = KPipeline(lang_code="a")

        def synth(text: str, out: Path) -> tuple[float, float]:
            t0 = time.time()
            audio = np.concatenate([a for _, _, a in pipe(text, voice="af_heart")])
            sf.write(str(out), audio, 24000)
            return round(time.time() - t0, 4), len(audio) / 24000

        return synth
    except Exception:
        return None


def _melo_synth() -> Callable[[str, Path], tuple[float, float]] | None:
    try:
        from melo.api import TTS  # type: ignore
        import soundfile as sf

        model = TTS(language="EN", device="auto")
        spk = model.hps.data.spk2id
        sid = spk.get("EN-INDIA", list(spk.values())[0])

        def synth(text: str, out: Path) -> tuple[float, float]:
            t0 = time.time()
            model.tts_to_file(text, sid, str(out), speed=1.0)
            import soundfile as sf2
            info = sf2.info(str(out))
            return round(time.time() - t0, 4), info.duration

        return synth
    except Exception:
        return None


def _eleven_synth(api_key: str | None) -> Callable[[str, Path], tuple[float, float]] | None:
    if not api_key:
        return None
    try:
        import httpx
        import soundfile as sf

        def synth(text: str, out: Path) -> tuple[float, float]:
            t0 = time.time()
            r = httpx.post(
                "https://api.elevenlabs.io/v1/text-to-speech/EXAVITQu4vr4xnSDxMaL",
                headers={"xi-api-key": api_key},
                json={"text": text, "model_id": "eleven_multilingual_v2"},
                timeout=120,
            )
            r.raise_for_status()
            out.write_bytes(r.content)
            info = sf.info(str(out))
            return round(time.time() - t0, 4), info.duration

        return synth
    except Exception:
        return None


def run(
    cfg: BenchConfig,
    prompt_file: Path,
    engines: dict[str, Callable[[str, Path], tuple[float, float]] | None],
    eleven_rate_usd_per_min: float = 0.18,
    force: bool = False,
) -> list[dict[str, Any]]:
    scripts = _load_scripts(prompt_file)
    proc = psutil.Process()
    rate = cfg.gpu_rate_usd_per_hr
    all_results: list[dict[str, Any]] = []

    for engine, synth in engines.items():
        cases = [
            {"case_id": f"{engine}_{s['id']}", "engine": engine, "script": s}
            for s in scripts
        ]

        def execute(case: dict[str, Any], _engine: str = engine, _synth=synth) -> AudioResult:
            s = case["script"]
            text = s["text"]
            res = AudioResult(
                case_id=case["case_id"], engine=_engine, script_id=s["id"],
                char_count=len(text), word_count=len(text.split()),
                long_form=bool(s.get("long_form")),
            )
            if _synth is None:
                res.status = "skipped"
                res.failure_reason = "engine unavailable (lib/key missing)"
                return res
            out = cfg.artifacts_dir / "tts" / f"{case['case_id']}.wav"
            out.parent.mkdir(parents=True, exist_ok=True)
            rss0 = proc.memory_info().rss / 1e6
            try:
                with GpuSampler() as sampler:
                    runtime, audio_dur = _synth(text, out)
                res.runtime_s = runtime
                res.audio_duration_s = round(audio_dur, 3)
                res.rtf = round(runtime / audio_dur, 4) if audio_dur else 0.0
                res.gpu = sampler.stats()
                res.peak_ram_mb = round(proc.memory_info().rss / 1e6 - rss0, 1)
                res.output_path = str(out)
                res.quality_auto = analyze_audio(out, res.char_count)
                res.status = "success" if out.exists() else "failure"
                if _engine == "elevenlabs":
                    res.cost_usd = round(audio_dur / 60 * eleven_rate_usd_per_min, 5)
                else:
                    res.cost_usd = cost.gpu_cost_usd(runtime, rate)  # ~0 on CPU
            except Exception as e:
                res.status = "failure"
                res.failure_reason = f"{type(e).__name__}: {e}"
            return res

        all_results += run_cases(f"tts_{engine}", cases, execute, cfg.results_dir, force=force)
    return all_results
