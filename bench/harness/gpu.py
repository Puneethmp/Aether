"""GPU telemetry sampler.

Background thread polls NVML at a fixed interval while a generation runs, then
returns aggregated GpuStats. Degrades gracefully to available=False (zeros) when
pynvml/NVIDIA is absent — so the harness still runs in --dry-run on a laptop.
"""

from __future__ import annotations

import threading
import time

from harness.metrics import GpuStats

try:  # optional dependency; absent on non-NVIDIA / dry-run
    import pynvml  # type: ignore

    pynvml.nvmlInit()
    _NVML = True
except Exception:
    _NVML = False


class GpuSampler:
    """Context manager: `with GpuSampler() as s: ...; stats = s.stats()`."""

    def __init__(self, device_index: int = 0, interval_s: float = 0.5) -> None:
        self.device_index = device_index
        self.interval_s = interval_s
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._util: list[float] = []
        self._vram: list[float] = []
        self._name = ""
        self._total_mb = 0.0

    def __enter__(self) -> GpuSampler:
        if _NVML:
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def _loop(self) -> None:
        h = pynvml.nvmlDeviceGetHandleByIndex(self.device_index)
        self._name = _decode(pynvml.nvmlDeviceGetName(h))
        self._total_mb = pynvml.nvmlDeviceGetMemoryInfo(h).total / 1e6
        while not self._stop.is_set():
            try:
                util = pynvml.nvmlDeviceGetUtilizationRates(h).gpu
                mem = pynvml.nvmlDeviceGetMemoryInfo(h).used / 1e6
                self._util.append(float(util))
                self._vram.append(float(mem))
            except Exception:
                pass
            time.sleep(self.interval_s)

    def stats(self) -> GpuStats:
        if not _NVML or not self._util:
            return GpuStats(available=_NVML, gpu_name=self._name, vram_total_mb=self._total_mb)
        return GpuStats(
            available=True,
            gpu_name=self._name,
            util_avg_pct=round(sum(self._util) / len(self._util), 1),
            util_peak_pct=round(max(self._util), 1),
            vram_avg_mb=round(sum(self._vram) / len(self._vram), 1),
            vram_peak_mb=round(max(self._vram), 1),
            vram_total_mb=round(self._total_mb, 1),
            samples=len(self._util),
        )


def current_vram_mb(device_index: int = 0) -> float:
    if not _NVML:
        return 0.0
    h = pynvml.nvmlDeviceGetHandleByIndex(device_index)
    return float(pynvml.nvmlDeviceGetMemoryInfo(h).used / 1e6)


def _decode(name: object) -> str:
    return name.decode() if isinstance(name, bytes) else str(name)
