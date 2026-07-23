from __future__ import annotations

from typing import Any

import pytest

from common1 import voice_command_runner
from common1.voice_command_runner import ControlCommand


@pytest.fixture
def recorded_controls(monkeypatch: pytest.MonkeyPatch) -> list[ControlCommand]:
    commands: list[ControlCommand] = []

    def record_control(
        command: ControlCommand,
        serial_client: Any,
        audio_player: Any,
        timeout_sec: float = 5.0,
    ) -> None:
        commands.append(command)

    monkeypatch.setattr(voice_command_runner, "_play_control", record_control)
    return commands


def _prepare(expectation: dict[str, Any]) -> list[ControlCommand]:
    cleanup_commands: list[ControlCommand] = []
    voice_command_runner._prepare_case(
        expectation,
        serial_client=object(),
        audio_player=object(),
        cleanup_commands=cleanup_commands,
    )
    return cleanup_commands


def test_english_target_wakes_in_chinese_then_switches_english(
    recorded_controls: list[ControlCommand],
) -> None:
    cleanup_commands = _prepare({"language": "en"})

    assert [command.audio for command in recorded_controls] == [
        "voice_audio/中文/你好，米塔.mp3",
        "voice_audio/中文/切换英文.mp3",
    ]
    assert [command.protocol for command in recorded_controls] == [
        voice_command_runner.WAKE_PROTOCOL,
        voice_command_runner.SWITCH_EN_PROTOCOL,
    ]
    assert cleanup_commands == []


def test_chinese_target_wakes_in_english_then_switches_chinese(
    recorded_controls: list[ControlCommand],
) -> None:
    cleanup_commands = _prepare({"language": "zh"})

    assert [command.audio for command in recorded_controls] == [
        "voice_audio/英文/hi,meta.mp3",
        "voice_audio/英文/Switch to Chinese.mp3",
    ]
    assert [command.protocol for command in recorded_controls] == [
        voice_command_runner.WAKE_PROTOCOL,
        voice_command_runner.SWITCH_ZH_PROTOCOL,
    ]
    assert cleanup_commands == []


def test_wake_word_case_still_prepares_target_language(
    recorded_controls: list[ControlCommand],
) -> None:
    cleanup_commands = _prepare({"language": "zh", "is_wake_command": True})

    assert [command.audio for command in recorded_controls] == [
        "voice_audio/英文/hi,meta.mp3",
        "voice_audio/英文/Switch to Chinese.mp3",
    ]
    assert cleanup_commands == []


def test_explicit_cleanup_is_preserved(
    recorded_controls: list[ControlCommand],
) -> None:
    cleanup_commands = _prepare(
        {
            "language": "zh",
            "is_wake_command": True,
            "cleanup": {
                "audio": "voice_audio/中文/退出学习.mp3",
                "protocol": "4F 05 01 02 92",
                "label": "退出学习",
            },
        }
    )

    assert [command.audio for command in recorded_controls] == [
        "voice_audio/英文/hi,meta.mp3",
        "voice_audio/英文/Switch to Chinese.mp3",
    ]
    assert cleanup_commands == [
        ControlCommand(
            "voice_audio/中文/退出学习.mp3",
            "4F 05 01 02 92",
            "退出学习",
        )
    ]


def test_already_in_target_language_uses_matching_wake_without_switch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    commands: list[ControlCommand] = []

    def fail_source_wake_then_record_target_wake(
        command: ControlCommand,
        serial_client: Any,
        audio_player: Any,
        timeout_sec: float = 5.0,
    ) -> None:
        commands.append(command)
        if len(commands) == 1:
            raise TimeoutError("source wake word was not recognized")

    monkeypatch.setattr(
        voice_command_runner,
        "_play_control",
        fail_source_wake_then_record_target_wake,
    )

    cleanup_commands = _prepare({"language": "en"})

    assert [command.audio for command in commands] == [
        "voice_audio/中文/你好，米塔.mp3",
        "voice_audio/英文/hi,meta.mp3",
    ]
    assert cleanup_commands == []
