from __future__ import annotations

import re
from dataclasses import asdict, dataclass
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


@dataclass(frozen=True)
class MotorMovement:
    motor: str
    sequence: int
    target_angle: float
    actual_angle: float | None
    speed: float | None
    target_line: str
    actual_line: str | None

    @property
    def error(self) -> float | None:
        if self.actual_angle is None:
            return None
        return self.actual_angle - self.target_angle

    def as_dict(self) -> dict[str, Any]:
        item = asdict(self)
        item["error"] = self.error
        return item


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
    rules = audio_logs or {}
    for item in rules.get("required", []):
        assert item.lower() in log_text.lower(), f"Required audio log not found: {item}"
    any_of = rules.get("any_of", [])
    if any_of:
        assert any(item.lower() in log_text.lower() for item in any_of), (
            f"None of the expected audio logs was found: {any_of}"
        )


def parse_motor_events(log_text: str) -> list[MotorEvent]:
    events: list[MotorEvent] = []
    for line in log_text.splitlines():
        target = MOTOR_TARGET_RE.search(line)
        if target:
            events.append(
                MotorEvent(target.group("motor").lower(), float(target.group("angle")), None, line, "target")
            )
        actual = MOTOR_ACTUAL_RE.search(line)
        if actual:
            events.append(
                MotorEvent(
                    actual.group("motor").lower(),
                    float(actual.group("angle")),
                    float(actual.group("speed")),
                    line,
                    "actual",
                )
            )
    return events


def parse_motor_movements(log_text: str) -> list[MotorMovement]:
    movements: list[MotorMovement] = []
    pending: dict[str, list[int]] = {}
    counters: dict[str, int] = {}
    for event in parse_motor_events(log_text):
        if event.kind == "target":
            counters[event.motor] = counters.get(event.motor, 0) + 1
            movements.append(
                MotorMovement(event.motor, counters[event.motor], event.angle, None, None, event.line, None)
            )
            pending.setdefault(event.motor, []).append(len(movements) - 1)
            continue
        motor_pending = pending.get(event.motor, [])
        if not motor_pending:
            continue
        index = motor_pending.pop(0)
        target = movements[index]
        movements[index] = MotorMovement(
            target.motor,
            target.sequence,
            target.target_angle,
            event.angle,
            event.speed,
            target.target_line,
            event.line,
        )
    return movements


def motor_summary(log_text: str) -> list[dict[str, Any]]:
    return [movement.as_dict() for movement in parse_motor_movements(log_text)]


def _assert_actual(movement: MotorMovement, tolerance: float, expected_speed: float | None = None) -> None:
    label = f"{movement.motor} movement #{movement.sequence}"
    assert movement.actual_angle is not None, f"Missing actual angle for {label}: {movement.target_line}"
    assert abs(movement.error or 0.0) <= tolerance, (
        f"{label} target={movement.target_angle}, actual={movement.actual_angle}, "
        f"error={movement.error}, tolerance={tolerance}"
    )
    if expected_speed is not None:
        assert movement.speed == expected_speed, (
            f"{label} speed={movement.speed}, expected={expected_speed}: {movement.actual_line}"
        )


def _ordered_matches(
    movements: list[MotorMovement], expected_angles: list[float], target_tolerance: float
) -> list[MotorMovement]:
    matches: list[MotorMovement] = []
    cursor = 0
    for expected in expected_angles:
        for index in range(cursor, len(movements)):
            if abs(movements[index].target_angle - expected) <= target_tolerance:
                matches.append(movements[index])
                cursor = index + 1
                break
        else:
            observed = [item.target_angle for item in movements]
            raise AssertionError(
                f"Expected ordered target angle {expected} not found after index {cursor}; observed={observed}"
            )
    return matches


def _assert_fixed(motor: str, movements: list[MotorMovement], rule: dict[str, Any]) -> None:
    expected = [float(value) for value in rule.get("expected_angles", [])]
    if not expected:
        return
    matches = _ordered_matches(movements, expected, float(rule.get("target_tolerance", 0.01)))
    speeds = rule.get("expected_speeds", [])
    tolerance = float(rule.get("actual_tolerance", 2.0))
    for index, movement in enumerate(matches):
        expected_speed = float(speeds[index]) if index < len(speeds) else None
        _assert_actual(movement, tolerance, expected_speed)


def _assert_random(motor: str, movements: list[MotorMovement], rule: dict[str, Any]) -> None:
    selected = movements
    if rule.get("exclude_zero", True):
        selected = [item for item in movements if abs(item.target_angle) > 0.01]
    angle_min = float(rule.get("angle_min", -45))
    angle_max = float(rule.get("angle_max", 45))
    for movement in selected:
        assert angle_min <= movement.target_angle <= angle_max, (
            f"{motor} movement #{movement.sequence} target {movement.target_angle} "
            f"outside [{angle_min}, {angle_max}]"
        )
        _assert_actual(movement, float(rule.get("actual_tolerance", 2.0)))

    count = len(selected)
    if rule.get("count_unit") == "cycles":
        assert count % 2 == 0, f"{motor} has {count} target movements; a cycle requires two movements"
        for left, right in zip(selected[::2], selected[1::2]):
            assert left.target_angle * right.target_angle < 0, (
                f"{motor} cycle does not alternate direction: {left.target_angle}, {right.target_angle}"
            )
        count //= 2

    allowed_counts = [int(value) for value in rule.get("allowed_counts", [])]
    if allowed_counts:
        assert count in allowed_counts, f"{motor} count is {count}, expected one of {allowed_counts}"
    else:
        minimum = int(rule.get("min_count", 0))
        maximum = int(rule.get("max_count", minimum))
        assert minimum <= count <= maximum, (
            f"{motor} count is {count}, expected between {minimum} and {maximum}"
        )


def assert_motor_logs(log_text: str, motor_logs: dict[str, Any] | None) -> None:
    movements = parse_motor_movements(log_text)
    by_motor: dict[str, list[MotorMovement]] = {}
    for movement in movements:
        by_motor.setdefault(movement.motor, []).append(movement)

    random_groups: dict[str, list[tuple[str, int]]] = {}
    for motor, rule in (motor_logs or {}).items():
        motor_movements = by_motor.get(motor.lower(), [])
        mode = rule.get("mode")
        if mode == "fixed":
            _assert_fixed(motor, motor_movements, rule)
        elif mode == "random":
            _assert_random(motor, motor_movements, rule)
            group = rule.get("group")
            if group:
                selected = motor_movements
                if rule.get("exclude_zero", True):
                    selected = [item for item in selected if abs(item.target_angle) > 0.01]
                random_groups.setdefault(group, []).append((motor, len(selected)))
        else:
            # Backwards-compatible support for the original range/count schema.
            required = bool(rule.get("required", False))
            minimum = int(rule.get("min_count", 1 if required else 0))
            assert len(motor_movements) >= minimum, (
                f"Motor {motor} count is {len(motor_movements)}, expected >= {minimum}"
            )
            for movement in motor_movements:
                if rule.get("angle_min") is not None:
                    assert movement.target_angle >= float(rule["angle_min"])
                if rule.get("angle_max") is not None:
                    assert movement.target_angle <= float(rule["angle_max"])

    for group, counts in random_groups.items():
        if len(counts) > 1:
            assert len({count for _, count in counts}) == 1, (
                f"Random motor group {group} has mismatched movement counts: {dict(counts)}"
            )


def assert_expected_response(log_text: str, expectation: dict[str, Any]) -> None:
    assert_protocol(log_text, expectation["expected_protocol"])
    assert_required_logs(log_text, expectation.get("required_logs"))
    assert_eye_logs(log_text, expectation.get("eye_logs"))
    assert_audio_logs(log_text, expectation.get("audio_logs"))
    assert_motor_logs(log_text, expectation.get("motor_logs"))
