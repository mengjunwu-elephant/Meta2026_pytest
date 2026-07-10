from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


MOTOR_TARGET_RE = re.compile(
    r"\b(?P<motor>Head|Neck|Tail)\s+begins\s+move\s+to\s+angle:\s*(?P<angle>-?\d+(?:\.\d+)?)",
    re.IGNORECASE,
)
MOTOR_ACTUAL_RE = re.compile(
    r"\b(?P<motor>head|neck|tail):\s*now_angle:\s*(?P<angle>-?\d+(?:\.\d+)?),"
    r"\s*speed_deg_per_s:\s*(?P<speed>-?\d+(?:\.\d+)?)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class MotorEvent:
    motor: str
    angle: float
    speed: float | None
    line: str
    kind: str


def protocol_pattern(protocol: str) -> re.Pattern[str]:
    compact = r"\s*".join(re.escape(part) for part in protocol.lower().split())
    return re.compile(rf"Serial communication data.*{compact}", re.IGNORECASE)


def assert_protocol(log_text: str, protocol: str) -> None:
    assert protocol_pattern(protocol).search(log_text), f"Expected protocol not found: {protocol}"


def assert_required_logs(log_text: str, required_logs: list[str] | None) -> None:
    for item in required_logs or []:
        assert item.lower() in log_text.lower(), f"Required log not found: {item}"


def assert_eye_logs(log_text: str, eye_logs: dict[str, Any] | None) -> None:
    for item in (eye_logs or {}).get("required", []):
        assert item.lower() in log_text.lower(), f"Required eye log not found: {item}"


def assert_audio_logs(log_text: str, audio_logs: dict[str, Any] | None) -> None:
    for item in (audio_logs or {}).get("required", []):
        assert item.lower() in log_text.lower(), f"Required audio log not found: {item}"


def parse_motor_events(log_text: str) -> list[MotorEvent]:
    events: list[MotorEvent] = []
    for line in log_text.splitlines():
        target = MOTOR_TARGET_RE.search(line)
        if target:
            events.append(
                MotorEvent(
                    motor=target.group("motor").lower(),
                    angle=float(target.group("angle")),
                    speed=None,
                    line=line,
                    kind="target",
                )
            )
        actual = MOTOR_ACTUAL_RE.search(line)
        if actual:
            events.append(
                MotorEvent(
                    motor=actual.group("motor").lower(),
                    angle=float(actual.group("angle")),
                    speed=float(actual.group("speed")),
                    line=line,
                    kind="actual",
                )
            )
    return events


def assert_motor_logs(log_text: str, motor_logs: dict[str, Any] | None) -> None:
    events = parse_motor_events(log_text)
    by_motor: dict[str, list[MotorEvent]] = {}
    for event in events:
        by_motor.setdefault(event.motor, []).append(event)

    for motor, rule in (motor_logs or {}).items():
        motor_events = by_motor.get(motor.lower(), [])
        required = bool(rule.get("required", False))
        min_count = int(rule.get("min_count", 1 if required else 0))
        if required or min_count:
            assert len(motor_events) >= min_count, (
                f"Motor {motor} count is {len(motor_events)}, expected >= {min_count}"
            )

        if not motor_events:
            continue

        angle_min = rule.get("angle_min")
        angle_max = rule.get("angle_max")
        for event in motor_events:
            if angle_min is not None:
                assert event.angle >= float(angle_min), (
                    f"Motor {motor} angle {event.angle} < {angle_min}: {event.line}"
                )
            if angle_max is not None:
                assert event.angle <= float(angle_max), (
                    f"Motor {motor} angle {event.angle} > {angle_max}: {event.line}"
                )


def assert_expected_response(log_text: str, expectation: dict[str, Any]) -> None:
    assert_protocol(log_text, expectation["expected_protocol"])
    assert_required_logs(log_text, expectation.get("required_logs"))
    assert_eye_logs(log_text, expectation.get("eye_logs"))
    assert_audio_logs(log_text, expectation.get("audio_logs"))
    assert_motor_logs(log_text, expectation.get("motor_logs"))
