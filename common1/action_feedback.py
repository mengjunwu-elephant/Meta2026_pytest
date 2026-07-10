from __future__ import annotations

from typing import Any

import pytest

from common1 import logger
from common1.log_assertions import assert_eye_logs, assert_motor_logs, assert_required_logs
from common1.operator_input import prompt_continue
from common1.report_utils import attach_json, attach_text, step
from common1.serial_client import SerialClient


def run_touch_feedback(case_key: str, expectation: dict[str, Any], serial_client: SerialClient) -> str:
    prompt = expectation.get("operator_prompt", "Please perform the touch action, then confirm.")
    timeout_sec = float(expectation.get("response_window_sec", 8))
    expected_actions = expectation.get("expected_actions")
    display_name = expectation.get("display_name", case_key)

    logger.info("开始执行触摸反馈用例: case=%s, display_name=%s", case_key, display_name)
    logger.info("触摸用例参数: response_window=%ss, prompt=%s", timeout_sec, prompt)

    if expected_actions and not expectation.get("fixed_action_firmware", False):
        logger.warning("固定动作固件未开启，跳过用例: case=%s", case_key)
        pytest.skip("固定动作固件未开启，跳过动作顺序断言用例。")

    with step("加载触摸动作期望"):
        attach_json(f"{case_key} 期望配置", expectation)
        attach_text("人工操作提示", prompt)

    with step("清空串口缓存"):
        logger.info("触摸用例步骤: 清空串口缓存")
        serial_client.clear_buffer()
        attach_text("串口缓存状态", "已清空")

    with step("提示测试员执行触摸动作"):
        logger.info("触摸用例步骤: 弹窗提示测试员执行动作")
        prompt_continue(prompt)
        logger.info("触摸用例步骤: 测试员已确认动作完成")
        attach_text("人工确认状态", "已确认")

    with step("截取触摸响应日志窗口"):
        logger.info("触摸用例步骤: 截取响应日志窗口 %ss", timeout_sec)
        response_text = serial_client.collect_for(timeout_sec)
        logger.info("触摸用例响应日志行数: %s", len(response_text.splitlines()))
        attach_text(f"{case_key} 串口响应日志", response_text)

    with step("断言触摸反馈日志"):
        logger.info("触摸用例步骤: 执行触摸反馈日志断言")
        assert_required_logs(response_text, expectation.get("required_logs"))
        assert_eye_logs(response_text, expectation.get("eye_logs"))
        assert_motor_logs(response_text, expectation.get("motor_logs"))
        logger.info("触摸反馈基础断言通过: case=%s", case_key)
        attach_text("断言结果", "通过")

    if expected_actions:
        with step("断言固定动作顺序"):
            logger.info("触摸用例步骤: 断言固定动作顺序 case=%s", case_key)
            _assert_actions_in_order(response_text, [str(item["action_id"]) for item in expected_actions])
            logger.info("固定动作顺序断言通过: case=%s", case_key)
            attach_text("固定动作顺序断言结果", "通过")

    logger.info("触摸反馈用例通过: case=%s", case_key)
    return response_text


def _assert_actions_in_order(log_text: str, action_ids: list[str]) -> None:
    current = 0
    lowered = log_text.lower()
    for action_id in action_ids:
        token = f"action {action_id}".lower()
        found = lowered.find(token, current)
        assert found >= 0, f"Expected action token not found in order: {token}"
        current = found + len(token)
