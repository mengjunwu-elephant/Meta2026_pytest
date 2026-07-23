from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from common1 import logger
from common1.audio_player import AudioPlayer
from common1.config_loader import project_path
from common1.log_assertions import (
    assert_expected_response,
    motor_summary,
    parse_motor_movements,
    protocol_pattern,
)
from common1.report_utils import attach_json, attach_text, step
from common1.serial_client import SerialClient


WAKE_PROTOCOL = "4F 00 01 01 5B"
SWITCH_EN_PROTOCOL = "4F 01 01 19 78"
SWITCH_ZH_PROTOCOL = "4F 01 01 1A 71"


@dataclass(frozen=True)
class ControlCommand:
    audio: str
    protocol: str
    label: str


def _play_control(
    command: ControlCommand,
    serial_client: SerialClient,
    audio_player: AudioPlayer,
    timeout_sec: float = 5.0,
) -> None:
    path = project_path(command.audio)
    logger.info("Control command: label=%s, audio=%s", command.label, path)
    serial_client.clear_buffer()
    audio_player.play_and_wait(path)
    match = serial_client.wait_for(protocol_pattern(command.protocol), timeout_sec)
    serial_client.collect_until_idle(
        include_since=match.timestamp,
        idle_sec=1.5,
        max_sec=8.0,
        min_sec=2.5,
    )


def _wake_command(language: str) -> ControlCommand:
    if language == "en":
        return ControlCommand("voice_audio/英文/hi,meta.mp3", WAKE_PROTOCOL, "English wake-up")
    return ControlCommand("voice_audio/中文/你好，米塔.mp3", WAKE_PROTOCOL, "Chinese wake-up")


def _switch_language_command(language: str) -> ControlCommand:
    if language == "en":
        return ControlCommand(
            "voice_audio/中文/切换英文.mp3",
            SWITCH_EN_PROTOCOL,
            "switch to English",
        )
    return ControlCommand(
        "voice_audio/英文/Switch to Chinese.mp3",
        SWITCH_ZH_PROTOCOL,
        "switch to Chinese",
    )


def _custom_cleanup(expectation: dict[str, Any]) -> ControlCommand | None:
    cleanup = expectation.get("cleanup")
    if not cleanup:
        return None
    return ControlCommand(cleanup["audio"], cleanup["protocol"], cleanup.get("label", "case cleanup"))


def _prepare_case(
    expectation: dict[str, Any],
    serial_client: SerialClient,
    audio_player: AudioPlayer,
    cleanup_commands: list[ControlCommand],
) -> None:
    target_language = expectation.get("language", "zh")
    source_language = "zh" if target_language == "en" else "en"
    try:
        _play_control(_wake_command(source_language), serial_client, audio_player)
    except TimeoutError:
        logger.warning(
            "Source-language wake-up failed; verify target language directly: "
            "source=%s, target=%s",
            source_language,
            target_language,
        )
        _play_control(_wake_command(target_language), serial_client, audio_player)
    else:
        _play_control(
            _switch_language_command(target_language),
            serial_client,
            audio_player,
        )

    cleanup = _custom_cleanup(expectation)
    if cleanup:
        cleanup_commands.append(cleanup)


def _log_motor_summary(case_key: str, response_text: str) -> list[dict[str, Any]]:
    summary = motor_summary(response_text)
    for movement in parse_motor_movements(response_text):
        logger.info(
            "Motor angle: case=%s, motor=%s, sequence=%s, target=%s, actual=%s, "
            "error=%s, speed=%s",
            case_key,
            movement.motor,
            movement.sequence,
            movement.target_angle,
            movement.actual_angle,
            movement.error,
            movement.speed,
        )
    return summary


def run_voice_command(
    case_key: str,
    expectation: dict[str, Any],
    serial_client: SerialClient,
    audio_player: AudioPlayer,
) -> str:
    audio_path: Path = project_path(expectation["audio"])
    timeout_sec = float(expectation.get("timeout_sec", 5))
    response_max_sec = float(expectation.get("response_max_sec", 20))
    response_idle_sec = float(expectation.get("response_idle_sec", 1.5))
    response_min_sec = float(expectation.get("response_min_sec", 5))
    protocol = expectation["expected_protocol"]
    display_name = expectation.get("display_name", case_key)

    logger.info(
        "Starting voice case: case=%s, display_name=%s, language=%s",
        case_key,
        display_name,
        expectation.get("language"),
    )
    cleanup_commands: list[ControlCommand] = []
    response_text = ""
    try:
        with step("准备设备语言和唤醒状态"):
            _prepare_case(expectation, serial_client, audio_player, cleanup_commands)

        with step("加载语音指令期望"):
            attach_json(f"{case_key} 期望配置", expectation)
            attach_text("音频路径", str(audio_path))
            attach_text("期望协议", protocol)

        with step("播放语音并等待协议返回"):
            serial_client.clear_buffer()
            audio_player.play_and_wait(audio_path)
            match = serial_client.wait_for(protocol_pattern(protocol), timeout_sec)
            attach_text("命中的协议日志", match.text)

        with step("采集本次响应日志"):
            response_text = serial_client.collect_until_idle(
                include_since=match.timestamp,
                idle_sec=response_idle_sec,
                max_sec=response_max_sec,
                min_sec=response_min_sec,
            )
            if match.text not in response_text:
                response_text = match.text + "\n" + response_text
            attach_text(f"{case_key} 串口响应日志", response_text)

        with step("汇总并校验协议、动画、音频和动作"):
            summary = _log_motor_summary(case_key, response_text)
            attach_json("电机逐次角度汇总", summary)
            assert_expected_response(response_text, expectation)
            attach_text("断言结果", "通过")
            logger.info("Voice command passed: case=%s", case_key)
        return response_text
    finally:
        for command in reversed(cleanup_commands):
            try:
                _play_control(command, serial_client, audio_player)
            except Exception:
                logger.exception("Case cleanup failed: case=%s, cleanup=%s", case_key, command.label)
