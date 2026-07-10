from __future__ import annotations

from typing import Any

from common1 import logger
from common1.audio_player import AudioPlayer
from common1.config_loader import project_path
from common1.log_assertions import assert_expected_response, protocol_pattern
from common1.report_utils import attach_json, attach_text, step
from common1.serial_client import SerialClient


def run_voice_command(
    case_key: str,
    expectation: dict[str, Any],
    serial_client: SerialClient,
    audio_player: AudioPlayer,
) -> str:
    audio_path = project_path(expectation["audio"])
    timeout_sec = float(expectation.get("timeout_sec", 3))
    response_window_sec = float(expectation.get("response_window_sec", 8))
    protocol = expectation["expected_protocol"]
    display_name = expectation.get("display_name", case_key)

    logger.info("开始执行语音指令用例: case=%s, display_name=%s", case_key, display_name)
    logger.info(
        "语音用例参数: audio=%s, protocol=%s, timeout=%ss, response_window=%ss",
        audio_path,
        protocol,
        timeout_sec,
        response_window_sec,
    )

    with step("加载语音指令期望"):
        attach_json(f"{case_key} 期望配置", expectation)
        attach_text("音频路径", str(audio_path))
        attach_text("期望协议码", protocol)

    with step("清空串口缓存"):
        logger.info("语音用例步骤: 清空串口缓存")
        serial_client.clear_buffer()
        attach_text("串口缓存状态", "已清空")

    with step("播放语音音频"):
        logger.info("语音用例步骤: 播放音频 %s", audio_path)
        audio_player.play_and_wait(audio_path)
        attach_text("已播放音频", str(audio_path))

    with step("等待串口协议返回"):
        logger.info("语音用例步骤: 等待协议返回 %s", protocol)
        match = serial_client.wait_for(protocol_pattern(protocol), timeout_sec)
        logger.info("语音用例命中协议日志: %s", match.text)
        attach_text("命中的协议日志行", match.text)

    with step("截取本次响应日志窗口"):
        logger.info("语音用例步骤: 截取响应日志窗口 %ss", response_window_sec)
        response_text = serial_client.collect_for(response_window_sec, include_since=match.timestamp)
        if match.text not in response_text:
            response_text = match.text + "\n" + response_text
        logger.info("语音用例响应日志行数: %s", len(response_text.splitlines()))
        attach_text(f"{case_key} 串口响应日志", response_text)

    with step("断言协议、眼部动画、音频和电机日志"):
        logger.info("语音用例步骤: 执行日志断言")
        assert_expected_response(response_text, expectation)
        logger.info("语音指令用例通过: case=%s", case_key)
        attach_text("断言结果", "通过")

    return response_text
