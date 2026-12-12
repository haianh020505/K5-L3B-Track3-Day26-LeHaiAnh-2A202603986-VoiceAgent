"""Bộ đếm latency từ log: các trường hợp đã gặp khi đo thật ở CP4."""

from __future__ import annotations

from voice_agent.latency import parse_turns

D = "2026-12-12 10:00:"
VAD = "Setting VAD params to: confidence=0.7 start_secs=0.2 stop_secs=0.2 min_volume=0.6"
START = "User started speaking (strategy: VADUserTurnStartStrategy#0)"
REOPEN = "User started speaking (strategy: TranscriptionUserTurnStartStrategy#0)"
EOT = "End of Turn result: EndOfTurnState.INCOMPLETE"
TIMEOUT = "End of Turn complete due to stop_secs. Silence in ms: 3000.0"
STOPPED = "User stopped speaking (strategy: TurnAnalyzerUserTurnStopStrategy#0)"
BOT = "Bot started speaking"


def log(*events: tuple[str, str]) -> list[str]:
    return [f"{D}{sec} | DEBUG | x - {text}" for sec, text in events]


def test_normal_turn_adds_vad_stop_secs():
    turns = parse_turns(
        log(
            ("00.000", VAD),
            ("01.000", START),
            ("03.000", EOT),
            ("03.010", STOPPED),
            ("04.500", BOT),
        )
    )
    assert [(t.perceived, t.pipeline) for t in turns] == [(1.7, 1.49)]


def test_hesitation_uses_last_vad_stop_and_counts_smart_turn_wait():
    turns = parse_turns(
        log(
            ("00.000", VAD),
            ("01.000", START),
            ("02.000", EOT),
            ("05.000", EOT),
            ("08.000", TIMEOUT),
            ("08.000", EOT),
            ("08.001", STOPPED),
            ("09.000", BOT),
        )
    )
    # Người dùng ngừng thật lúc 05.000 - 0.2, không phải chỗ ngập ngừng 02.000.
    assert [(t.perceived, t.pipeline) for t in turns] == [(4.2, 1.0)]


def test_late_transcription_reopen_keeps_first_stop():
    turns = parse_turns(
        log(
            ("00.000", VAD),
            ("01.000", START),
            ("02.000", EOT),
            ("02.010", STOPPED),
            ("02.020", REOPEN),
            ("07.000", STOPPED),
            ("08.000", BOT),
        )
    )
    assert [(t.perceived, t.pipeline) for t in turns] == [(6.2, 5.99)]
