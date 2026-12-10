"""Диагностика микрофона: записать несколько секунд и прогнать через движки.

    python scripts/debug_mic.py 8

Пишет N секунд с микрофона в .tmp/mic_debug.wav, режет по VAD так же, как
приложение, и печатает распознанный текст по сегментам для Parakeet и GigaAM.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import sounddevice as sd  # noqa: E402

from app.engines import Engines  # noqa: E402
from app.segmenter import FRAME, SAMPLE_RATE, VoiceSegmenter  # noqa: E402


def main() -> int:
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    print(f"Говорите {seconds} секунд...", flush=True)
    rec = sd.rec(seconds * SAMPLE_RATE, samplerate=SAMPLE_RATE, channels=1, dtype="float32")
    sd.wait()
    audio = rec[:, 0].copy()

    peak = float(np.max(np.abs(audio)))
    rms = float(np.sqrt(np.mean(audio**2)))
    print(f"записано {len(audio) / SAMPLE_RATE:.1f} с, пик {peak:.3f}, RMS {rms:.4f}")

    out = ROOT / ".tmp" / "mic_debug.wav"
    out.parent.mkdir(exist_ok=True)
    sf.write(str(out), audio, SAMPLE_RATE)
    print(f"файл: {out}")

    segmenter = VoiceSegmenter()
    segments = []
    for start in range(0, len(audio) - FRAME + 1, FRAME):
        segment = segmenter.feed(audio[start : start + FRAME])
        if segment is not None:
            segments.append(segment)
    tail = segmenter.flush()
    if tail is not None:
        segments.append(tail)
    print(f"VAD нашёл {len(segments)} сегментов: "
          + ", ".join(f"{len(s) / SAMPLE_RATE:.2f} с" for s in segments))

    engines = Engines()
    for short in ("parakeet_v3", "gigaam"):
        try:
            engine = engines.get(short)
        except Exception as exc:  # noqa: BLE001
            print(f"{short}: недоступен ({exc})")
            continue
        if not segments:
            print(f"{short}: (пусто)")
            continue
        for index, segment in enumerate(segments, 1):
            try:
                text = engine.transcribe(segment, language="ru")
            except Exception as exc:  # noqa: BLE001
                text = f"ошибка: {exc}"
            print(f"{short} сегмент {index} ({len(segment) / SAMPLE_RATE:.2f} с): {text!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
