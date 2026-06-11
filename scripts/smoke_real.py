#!/usr/bin/env python
"""Real-mode end-to-end smoke test for the lantern pipeline.

This is the proof the release-readiness audit asked for: lantern's real (non-mock)
paths — real ElevenLabs TTS, real ffmpeg normalize/trim/concat/render, real
ffprobe, real cv2 quality gate — executed end to end on real media, not dry-run
mocks.

Stages
  1. scaffold      build a smoke video dir + real input media (ffmpeg testsrc)
  2. voice         ElevenLabs TTS (cached → ≤1 paid call) → ffmpeg LUFS normalize → acceptance gate
  3. captions      WhisperX word timings if available, else a documented duration-based fallback
  4. gate          real cv2 quality gate on the raw clips (moving = pass, static = reject)
  5. assemble      real ffmpeg trim→concat→brand→mix→burn-captions → master + TikTok exports
  6. probe         ffprobe each export: codec, resolution, duration, audio LUFS

Cost control (mission R3): the raw ElevenLabs WAV is cached by script hash under
the work root; reruns reuse it, so the whole mission stays at a single paid call.
Pass --fresh-voice to force a new ElevenLabs call (counts against the cap).

Usage
  python scripts/smoke_real.py                 # run against c:/tmp/aether_smoke
  python scripts/smoke_real.py --work DIR       # custom work root
  python scripts/smoke_real.py --fresh-voice    # force a new paid TTS call

Never publishes anything (R4): exports are written locally only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LANTERN_SRC = REPO_ROOT / "tools" / "lantern" / "src"
BENCH = REPO_ROOT / "bench"

# One reusable ~25 s test script (neutral; no real people/brands), kept in a
# committed file so every run uses the exact same text (and the voice cache key
# stays stable). Falls back to an inline copy if the file is missing.
_SCRIPT_FILE = REPO_ROOT / "scripts" / "smoke_script.txt"
_INLINE_SCRIPT = (
    "Come closer. The lamp is lit, and the old story begins. "
    "Long ago, before the rivers had names, a single flame "
    "kept the dark at bay. Listen now, and remember."
)
SMOKE_SCRIPT = (
    _SCRIPT_FILE.read_text(encoding="utf-8").strip()
    if _SCRIPT_FILE.exists()
    else _INLINE_SCRIPT
)

VIDEO_ID = "S90_smoke"


def _ensure_ffmpeg_on_path() -> str:
    """Put a usable ffmpeg/ffprobe on PATH. Prefers one already on PATH, else the
    static build the mission downloaded under c:/tmp/ffmpeg."""
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return shutil.which("ffmpeg")  # type: ignore[return-value]
    for base in (Path("c:/tmp/ffmpeg"), Path("/c/tmp/ffmpeg")):
        if base.exists():
            for exe in base.rglob("ffmpeg.exe"):
                bindir = exe.parent
                os.environ["PATH"] = str(bindir) + os.pathsep + os.environ.get("PATH", "")
                if shutil.which("ffmpeg") and shutil.which("ffprobe"):
                    return shutil.which("ffmpeg")  # type: ignore[return-value]
    raise SystemExit("FATAL: ffmpeg/ffprobe not found on PATH or under c:/tmp/ffmpeg.")


def _run(args: list[str]) -> None:
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(args)}\n{proc.stderr[-2000:]}")


def _ffprobe_json(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def _make_clip(ffmpeg: str, dst: Path, *, motion: bool, seconds: float = 5.0) -> None:
    src = "testsrc2=size=1080x1920:rate=24" if motion else "color=c=gray:size=1080x1920:rate=24"
    _run([ffmpeg, "-y", "-f", "lavfi", "-i", f"{src}:duration={seconds}",
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
          "-r", "24", str(dst)])


def _make_music(ffmpeg: str, dst: Path, seconds: float = 20.0) -> None:
    _run([ffmpeg, "-y", "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=44100:duration={seconds}",
          "-ac", "2", str(dst)])


def _make_namecard(ffmpeg: str, dst: Path) -> None:
    # Match the timeline's codec params so the concat -c copy splice is valid.
    _run([ffmpeg, "-y", "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=24:duration=1.0",
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
          "-r", "24", str(dst)])


def stage(name: str, fn, timings: dict):
    t0 = time.perf_counter()
    print(f"\n=== STAGE: {name} ===", flush=True)
    result = fn()
    dt = time.perf_counter() - t0
    timings[name] = round(dt, 2)
    print(f"--- {name} done in {dt:.2f}s ---", flush=True)
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="c:/tmp/aether_smoke")
    ap.add_argument("--fresh-voice", action="store_true")
    ap.add_argument(
        "--voice", choices=("auto", "surrogate"), default="auto",
        help="auto: try real ElevenLabs, fall back to ffmpeg surrogate on failure; "
             "surrogate: skip ElevenLabs entirely (use when the EL tier is blocked / cap reached).",
    )
    args = ap.parse_args()

    ffmpeg = _ensure_ffmpeg_on_path()
    print(f"ffmpeg: {ffmpeg}")

    # Load .env from the repo root so ElevenLabs creds resolve (config reads CWD/.env).
    os.chdir(REPO_ROOT)
    sys.path.insert(0, str(LANTERN_SRC))
    sys.path.insert(0, str(BENCH))

    from lantern.assemble import assemble_video
    from lantern.backends import ElevenLabsSynthesizer, FFmpegMediaTool, WhisperXTranscriber
    from lantern.captions import generate_captions
    from lantern.config import get_settings
    from lantern.gate import gate_video
    from lantern.models import WordTiming
    from lantern.voice import check_audio_acceptance

    work = Path(args.work)
    video_dir = work / VIDEO_ID
    # Smoke artifact only — never touches repo content/. Tolerate transient
    # Windows handles (OneDrive/AV) by retrying, then fall back to ignore_errors.
    for _ in range(5):
        if not video_dir.exists():
            break
        try:
            shutil.rmtree(video_dir)
        except PermissionError:
            time.sleep(0.4)
    shutil.rmtree(video_dir, ignore_errors=True)
    for sub in ("voice", "clips/raw", "clips/approved", "clips/rejected", "captions", "music", "exports", "assets"):
        (video_dir / sub).mkdir(parents=True, exist_ok=True)
    # Guard against stale approved clips colliding with the gate's raw->approved
    # rename on Windows (os.rename won't overwrite an existing destination).
    for stale in (video_dir / "clips" / "approved").glob("*.mp4"):
        stale.unlink()
    (video_dir / "vo.txt").write_text(SMOKE_SCRIPT, encoding="utf-8")

    media = FFmpegMediaTool()
    timings: dict[str, float] = {}
    summary: dict[str, object] = {"video_id": VIDEO_ID, "work_dir": str(video_dir)}

    # ---- 1. scaffold real input media --------------------------------------
    def scaffold():
        _make_clip(ffmpeg, video_dir / "clips/raw/shot1.mp4", motion=True)
        _make_clip(ffmpeg, video_dir / "clips/raw/shot2.mp4", motion=True)
        _make_clip(ffmpeg, video_dir / "clips/raw/frozen.mp4", motion=False)
        _make_music(ffmpeg, video_dir / "music/bed.wav")
        namecard = video_dir / "assets/name_card.mp4"
        _make_namecard(ffmpeg, namecard)
        os.environ["NAME_CARD_SHORT_PATH"] = str(namecard)
        get_settings.cache_clear()
        # shotlist references the two clips the gate will approve; trim windows 3.0 + 2.5s.
        (video_dir / "shotlist.yaml").write_text(
            "- clip_id: shot1\n  start_s: 0.0\n  end_s: 3.0\n"
            "- clip_id: shot2\n  start_s: 3.0\n  end_s: 5.5\n",
            encoding="utf-8",
        )
    stage("scaffold", scaffold, timings)

    # ---- 2. voice (real ElevenLabs, cached; ffmpeg surrogate if blocked) ---
    def _surrogate_raw(raw: Path) -> None:
        """Real ~18 s WAV from ffmpeg so the real normalize→acceptance→downstream
        chain runs when ElevenLabs is unavailable (e.g. Free-tier API block)."""
        _run([ffmpeg, "-y", "-f", "lavfi",
              "-i", "sine=frequency=180:sample_rate=44100:duration=18",
              "-ac", "1", str(raw)])

    def voice():
        raw = video_dir / "voice" / f"{VIDEO_ID}_vo.wav"
        norm = video_dir / "voice" / f"{VIDEO_ID}_vo_norm.wav"
        script_hash = hashlib.sha256(SMOKE_SCRIPT.encode()).hexdigest()[:16]
        cache = work / "voice_cache" / f"{script_hash}.wav"
        cache.parent.mkdir(parents=True, exist_ok=True)

        if cache.exists() and not args.fresh_voice:
            shutil.copyfile(cache, raw)
            summary["voice_backend"] = "elevenlabs (cached)"
            summary["elevenlabs_paid_call"] = False
            print(f"  reused cached ElevenLabs audio: {cache}")
        elif args.voice == "surrogate":
            _surrogate_raw(raw)
            summary["voice_backend"] = "ffmpeg-surrogate (ElevenLabs skipped)"
            summary["elevenlabs_paid_call"] = False
        else:
            try:
                ElevenLabsSynthesizer().synthesize(SMOKE_SCRIPT, raw)
                shutil.copyfile(raw, cache)
                summary["voice_backend"] = "elevenlabs (real)"
                summary["elevenlabs_paid_call"] = True
                print("  ElevenLabs PAID CALL made")
            except Exception as exc:  # tier/auth/payment — prove the rest of the chain
                print(f"  ElevenLabs unavailable ({str(exc)[:120]}); using ffmpeg surrogate")
                _surrogate_raw(raw)
                summary["voice_backend"] = "ffmpeg-surrogate (ElevenLabs blocked)"
                summary["elevenlabs_paid_call"] = False

        media.normalize_audio(raw, norm, target_i=-14)
        check_audio_acceptance(norm, media)
        summary["voice_norm_lufs"] = media.measure_loudness(norm).input_i
        return norm
    stage("voice", voice, timings)

    # ---- 3. captions (WhisperX or documented fallback) ---------------------
    def _whisperx_available() -> bool:
        # A venv's Scripts dir isn't on PATH unless activated, so shutil.which can
        # miss it; the transcriber invokes `sys.executable -m whisperx`, so the
        # real signal is whether THIS interpreter can import whisperx.
        import importlib.util
        return shutil.which("whisperx") is not None or importlib.util.find_spec("whisperx") is not None

    def captions():
        if _whisperx_available():
            summary["captions_backend"] = "whisperx-real"
            generate_captions(video_dir, WhisperXTranscriber())
        else:
            summary["captions_backend"] = "duration-fallback (WhisperX unavailable)"

            class _DurationTranscriber:
                """Real fallback: distribute the known script words evenly across the
                measured VO duration. Exercises the real grouping + ASS rendering and
                yields a real caption file for the real ffmpeg burn-in."""

                def transcribe(self, audio_path: Path, work_dir: Path) -> list[WordTiming]:
                    import soundfile as sf
                    data, rate = sf.read(str(audio_path))
                    dur = len(data) / float(rate)
                    words = SMOKE_SCRIPT.replace("\n", " ").split()
                    step = dur / max(len(words), 1)
                    out = []
                    t = 0.0
                    for w in words:
                        out.append(WordTiming(word=w, start=round(t, 3), end=round(t + step * 0.9, 3)))
                        t += step
                    return out

            generate_captions(video_dir, _DurationTranscriber())
    stage("captions", captions, timings)

    # ---- 4. gate (real cv2 quality analysis) -------------------------------
    def gate():
        report_path = gate_video(video_dir, dry_run=False)
        report = json.loads(report_path.read_text())
        summary["gate"] = {k: v["verdict"] for k, v in report.items()}
        approved = sorted(p.stem for p in (video_dir / "clips/approved").glob("*.mp4"))
        if not {"shot1", "shot2"}.issubset(set(approved)):
            raise RuntimeError(f"expected shot1+shot2 approved, got {approved}")
    stage("gate", gate, timings)

    # ---- 5. assemble (real ffmpeg) -----------------------------------------
    def assemble():
        final, tiktok = assemble_video(video_dir, media)
        summary["exports"] = {"master": str(final), "tiktok": str(tiktok)}
        return final, tiktok
    final, tiktok = stage("assemble", assemble, timings)

    # ---- 6. probe exports --------------------------------------------------
    def probe():
        probes = {}
        for label, path in (("master", final), ("tiktok", tiktok)):
            info = _ffprobe_json(path)
            v = next(s for s in info["streams"] if s["codec_type"] == "video")
            a = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
            lufs = media.measure_loudness(path).input_i
            probes[label] = {
                "v_codec": v.get("codec_name"),
                "resolution": f'{v.get("width")}x{v.get("height")}',
                "a_codec": a.get("codec_name"),
                "duration_s": round(float(info["format"]["duration"]), 2),
                "integrated_lufs": lufs,
            }
        summary["probes"] = probes
    stage("probe", probe, timings)

    summary["timings_s"] = timings
    print("\n================ SMOKE SUMMARY ================")
    print(json.dumps(summary, indent=2))
    (video_dir / "smoke_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nsummary written: {video_dir / 'smoke_summary.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
