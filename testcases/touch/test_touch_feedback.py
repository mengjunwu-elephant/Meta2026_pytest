from __future__ import annotations

import allure
import pytest

from common1.action_feedback import run_touch_feedback


TOUCH_CASE_KEYS = [
    "touch_head_short",
    "touch_back_short",
    "touch_head_fixed_actions",
]


@allure.epic("Meta2026")
@allure.feature("触摸反馈")
@pytest.mark.parametrize("case_key", TOUCH_CASE_KEYS, ids=TOUCH_CASE_KEYS)
def test_touch_feedback(case_key, touch_expectations, serial_client):
    expectation = touch_expectations[case_key]
    allure.dynamic.story(expectation["display_name"])
    allure.dynamic.title(f"触摸反馈-{expectation['display_name']}")
    run_touch_feedback(case_key, expectation, serial_client)
