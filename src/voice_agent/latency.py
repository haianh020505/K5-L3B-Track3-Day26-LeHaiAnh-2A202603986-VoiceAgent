"""Tính latency từng lượt từ log của ``voice-agent run`` (dùng cho bảng tuning ở ARCHITECTURE.md).

Chạy: ``python -m voice_agent.latency logs/run-cfg0.log [logs/run-cfg1.log ...]``

Hai số cho mỗi lượt:

- perceived: từ lúc người dùng thật sự ngừng nói đến ``Bot started speaking``. Mốc ngừng nói là
  lần smart turn phân tích cuối cùng do VAD dừng (``End of Turn result``) trừ đi ``stop_secs``,
  vì VAD chỉ báo im lặng sau ``VAD_STOP_SECS``. Lần phân tích lại do hết giờ chờ (``complete due
  to stop_secs``) không phải lúc người dùng dừng nên bỏ qua.
- pipeline: từ ``User stopped speaking`` đầu tiên của lượt đến ``Bot started speaking``. Không gồm
  thời gian smart turn chờ khi nó đoán câu chưa xong.

Chỉ ``VADUserTurnStartStrategy`` mở lượt mới. Lượt mở lại do transcription tới muộn
(``TranscriptionUserTurnStartStrategy``) vẫn là câu cũ.
"""

from __future__ import annotations

import re
import statistics
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)")
_STOP_SECS = re.compile(r"Setting VAD params to: .*stop_secs=([\d.]+)")


@dataclass(frozen=True)
class Turn:
    bot_started: str  # HH:MM:SS.mmm
    perceived: float
    pipeline: float


def parse_turns(lines: list[str]) -> list[Turn]:
    stop_secs = 0.0
    eot: float | None = None
    stopped: float | None = None
    timeout_eot = False
    turns: list[Turn] = []
    for raw in lines:
        line = _ANSI.sub("", raw)
        match = _TS.match(line)
        if not match:
            continue
        t = datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S.%f").timestamp()
        if found := _STOP_SECS.search(line):
            stop_secs = float(found.group(1))
        elif "User started speaking" in line and "VADUserTurnStartStrategy" in line:
            eot = stopped = None
        elif "complete due to stop_secs" in line:
            timeout_eot = True
        elif "End of Turn result" in line:
            if not timeout_eot and stopped is None:
                eot = t
            timeout_eot = False
        elif "User stopped speaking" in line and stopped is None:
            stopped = t
        elif "Bot started speaking" in line and stopped is not None:
            speech_end = (eot if eot is not None else stopped) - stop_secs
            turns.append(
                Turn(match.group(1)[11:23], round(t - speech_end, 2), round(t - stopped, 2))
            )
            eot = stopped = None
    return turns


def _summary(values: list[float]) -> str:
    p90 = statistics.quantiles(values, n=10)[-1] if len(values) > 1 else values[0]
    return (
        f"mean={statistics.mean(values):.2f}s median={statistics.median(values):.2f}s "
        f"p90={p90:.2f}s max={max(values):.2f}s"
    )


def main(paths: list[str]) -> int:
    for path in paths:
        turns = parse_turns(Path(path).read_text(encoding="utf-8", errors="replace").splitlines())
        print(f"== {path}: {len(turns)} lượt (perceived | pipeline)")
        for turn in turns:
            print(f"  {turn.bot_started}  {turn.perceived:5.2f}s | {turn.pipeline:5.2f}s")
        if turns:
            print("  perceived:", _summary([t.perceived for t in turns]))
            print("  pipeline: ", _summary([t.pipeline for t in turns]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
