"""Lightweight single-inference RAM and latency monitor for CampusMind AI.

Measures peak Python process RSS (in MB) via periodic ``psutil`` sampling,
alongside retrieval latency, generation latency, and total response latency
for a single question without running the 25-question benchmark.

Usage (from project root, with Ollama running):
    .\venv\Scripts\python.exe scripts/measure_ram.py
    .\venv\Scripts\python.exe scripts/measure_ram.py --question "In which semester is Generative AI offered?"
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import time
from pathlib import Path

try:
    import psutil
except ImportError:
    print(
        "Error: 'psutil' is required to measure process RSS.\n"
        "Install it with:\n"
        "    .\\venv\\Scripts\\python.exe -m pip install psutil",
        file=sys.stderr,
    )
    sys.exit(1)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class _PeakRssMonitor:
    """Background sampler that records maximum Python process RSS in bytes."""

    def __init__(self, interval_s: float = 0.05) -> None:
        self._process = psutil.Process(os.getpid())
        self._interval_s = interval_s
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._peak_rss_bytes = self._process.memory_info().rss
        self._thread = threading.Thread(target=self._sample_loop, daemon=True)

    def sample_now(self) -> int:
        rss = self._process.memory_info().rss
        with self._lock:
            if rss > self._peak_rss_bytes:
                self._peak_rss_bytes = rss
            return self._peak_rss_bytes

    def _sample_loop(self) -> None:
        while not self._stop_event.wait(self._interval_s):
            self.sample_now()

    def start(self) -> None:
        self.sample_now()
        self._thread.start()

    def stop(self) -> float:
        self._stop_event.set()
        self._thread.join(timeout=1.0)
        peak_bytes = self.sample_now()
        return round(peak_bytes / (1024 * 1024), 2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Single-inference RAM & latency check.")
    parser.add_argument(
        "--question",
        default="In which semester is Generative AI offered?",
        help="Single syllabus question to run.",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=0.05,
        help="RSS sampling interval in seconds (default: 0.05).",
    )
    args = parser.parse_args()

    monitor = _PeakRssMonitor(interval_s=args.interval)
    monitor.start()
    try:
        from core import rag_pipeline

        monitor.sample_now()
        t_ret0 = time.perf_counter()
        context, sources = rag_pipeline.retrieve_context(args.question)
        retrieval_s = time.perf_counter() - t_ret0
        monitor.sample_now()

        t_gen0 = time.perf_counter()
        answer = rag_pipeline.generate_answer(args.question, context)
        generation_s = time.perf_counter() - t_gen0
        monitor.sample_now()
    finally:
        peak_mb = monitor.stop()

    pages = [s["page_number"] for s in sources]

    print("=== CampusMind AI Single-Inference Measurement ===")
    print(f"Question         : {args.question}")
    print(f"Retrieved Pages  : {pages}")
    print(f"Retrieval Time   : {retrieval_s:.4f} s")
    print(f"Generation Time  : {generation_s:.4f} s")
    print(f"Total Time       : {retrieval_s + generation_s:.4f} s")
    print(f"Peak Python RSS  : {peak_mb:.2f} MB")
    print("Note: Peak Python RSS excludes the separate Ollama server process.")
    print(f"Answer Preview   : {answer[:200].replace(chr(10), ' ')}...")


if __name__ == "__main__":
    main()
