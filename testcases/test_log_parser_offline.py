from __future__ import annotations

from pathlib import Path

from common1.config_loader import load_expectations
from common1.log_assertions import assert_expected_response, parse_motor_events


def test_parse_com6_wake_log_sample():
    log_path = Path("doc") / "ReceivedTofile-COM6-2026_7_10_9-38-17.DAT"
    log_text = log_path.read_text(encoding="utf-8", errors="replace")
    expectation = load_expectations("test_data/voice_expectations.yaml")["hello_meta"]

    assert_expected_response(log_text, expectation)

    motors = parse_motor_events(log_text)
    assert any(event.motor == "head" for event in motors)
    assert any(event.motor == "neck" for event in motors)
    assert any(event.motor == "tail" for event in motors)
