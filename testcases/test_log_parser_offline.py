from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

from common1.config_loader import load_expectations, project_path
from common1.log_assertions import (
    assert_audio_logs,
    assert_motor_logs,
    assert_protocol,
    parse_motor_events,
    parse_motor_movements,
)


def _movement_log(motor: str, target: float, actual: float, speed: float) -> str:
    return (
        f"{motor.title()} begins move to angle: {target:.2f}\n"
        f"{motor.lower()}: now_angle: {actual:.6f}, speed_deg_per_s: {speed:g}"
    )


def test_voice_inventory_has_every_audio_once():
    expectations = load_expectations("test_data/voice_expectations.yaml")
    assert len(expectations) == 90
    assert Counter(item["language"] for item in expectations.values()) == {"zh": 52, "en": 38}

    configured = [project_path(item["audio"]).resolve() for item in expectations.values()]
    available = [path.resolve() for path in Path("voice_audio").glob("*/*.mp3")]
    assert len(configured) == len(set(configured)), "An audio file is configured more than once"
    assert set(configured) == set(available)
    assert len({item["expected_protocol"] for item in expectations.values()}) == 34


def test_same_protocol_synonyms_share_response_behavior():
    expectations = load_expectations("test_data/voice_expectations.yaml")
    behavior_fields = ("eye_logs", "audio_logs", "motor_logs")
    by_protocol: dict[str, list[dict]] = {}
    for item in expectations.values():
        by_protocol.setdefault(item["expected_protocol"], []).append(item)
    for protocol, cases in by_protocol.items():
        expected = {field: cases[0].get(field) for field in behavior_fields}
        for case in cases[1:]:
            assert {field: case.get(field) for field in behavior_fields} == expected, protocol


def test_parse_historical_dat_samples():
    log_path = Path("doc") / "ReceivedTofile-COM6-2026_7_10_9-38-17.DAT"
    log_text = log_path.read_text(encoding="utf-8", errors="replace")
    assert_protocol(log_text, "4F 00 01 01 5B")
    events = parse_motor_events(log_text)
    movements = parse_motor_movements(log_text)
    assert any(event.motor == "head" for event in events)
    assert any(item.motor == "neck" and item.actual_angle is not None for item in movements)
    assert any(item.motor == "tail" and item.actual_angle is not None for item in movements)


def test_motor_pairing_and_fixed_sequence_with_tolerance():
    log_text = "\n".join(
        [
            _movement_log("head", 30, 29.4, 60),
            _movement_log("head", -30, -29.2, 60),
        ]
    )
    rule = {
        "head": {
            "mode": "fixed",
            "expected_angles": [30, -30],
            "expected_speeds": [60, 60],
            "actual_tolerance": 2,
        }
    }
    assert_motor_logs(log_text, rule)
    movements = parse_motor_movements(log_text)
    assert [item.sequence for item in movements] == [1, 2]
    assert movements[0].error == pytest.approx(-0.6)


@pytest.mark.parametrize(
    ("log_text", "rule", "message"),
    [
        (
            "Head begins move to angle: 30.00",
            {"head": {"mode": "fixed", "expected_angles": [30]}},
            "Missing actual angle",
        ),
        (
            _movement_log("head", 30, 34, 60),
            {"head": {"mode": "fixed", "expected_angles": [30], "actual_tolerance": 2}},
            "tolerance",
        ),
        (
            _movement_log("head", 46, 46, 60),
            {"head": {"mode": "random", "min_count": 1, "max_count": 1}},
            "outside",
        ),
        (
            _movement_log("head", 20, 20, 60),
            {"head": {"mode": "random", "min_count": 2, "max_count": 3}},
            "count",
        ),
    ],
)
def test_motor_failures_are_actionable(log_text, rule, message):
    with pytest.raises(AssertionError, match=message):
        assert_motor_logs(log_text, rule)


def test_random_tail_cycles_and_allowed_counts():
    log_text = "\n".join(
        _movement_log("tail", angle, angle - (0.4 if angle > 0 else -0.4), 120)
        for angle in (-45, 45, -45, 45, -45, 45)
    )
    assert_motor_logs(
        log_text,
        {
            "tail": {
                "mode": "random",
                "count_unit": "cycles",
                "allowed_counts": [1, 3, 5, 7],
                "angle_min": -45,
                "angle_max": 45,
                "actual_tolerance": 2,
            }
        },
    )


def test_random_head_neck_group_requires_matching_counts():
    log_text = "\n".join(
        [
            _movement_log("head", 20, 20, 70),
            _movement_log("head", -20, -20, 80),
            _movement_log("neck", 15, 15, 70),
        ]
    )
    rule = {
        motor: {
            "mode": "random",
            "group": "head_motion",
            "min_count": 1,
            "max_count": 2,
        }
        for motor in ("head", "neck")
    }
    with pytest.raises(AssertionError, match="mismatched movement counts"):
        assert_motor_logs(log_text, rule)


def test_fixed_sequence_wrong_order_fails():
    log_text = "\n".join(
        [_movement_log("head", -30, -30, 60), _movement_log("head", 30, 30, 60)]
    )
    with pytest.raises(AssertionError, match="ordered target angle"):
        assert_motor_logs(
            log_text,
            {"head": {"mode": "fixed", "expected_angles": [30, -30]}},
        )


def test_audio_any_of_accepts_one_candidate_and_rejects_none():
    rule = {"any_of": ["/0001.mp3", "/0003.mp3"]}
    assert_audio_logs("Playing: /0003.mp3", rule)
    with pytest.raises(AssertionError, match="None of"):
        assert_audio_logs("Playing: /0007.mp3", rule)
