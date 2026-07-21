from __future__ import annotations

import allure
import pytest

from common1.config_loader import load_expectations
from common1.voice_command_runner import run_voice_command


VOICE_EXPECTATIONS = load_expectations("test_data/voice_expectations.yaml")


def _case_parameter(case_key: str, expectation: dict):
    marks = [pytest.mark.voice]
    language = expectation["language"]
    marks.append(pytest.mark.language_en if language == "en" else pytest.mark.language_zh)
    for tag in expectation.get("tags", []):
        if tag == "random_action":
            marks.append(pytest.mark.random_action)
        elif tag == "stateful":
            marks.append(pytest.mark.stateful)
    return pytest.param(case_key, id=case_key, marks=marks)


VOICE_CASES = [_case_parameter(key, value) for key, value in VOICE_EXPECTATIONS.items()]


@allure.epic("Meta2026")
@allure.feature("语音指令")
@pytest.mark.parametrize("case_key", VOICE_CASES)
def test_voice_command(case_key, voice_expectations, serial_client, audio_player):
    expectation = voice_expectations[case_key]
    language_name = "英文" if expectation["language"] == "en" else "中文"
    allure.dynamic.story(language_name)
    allure.dynamic.title(f"{language_name}语音指令 - {expectation['display_name']}")
    allure.dynamic.parameter("language", expectation["language"])
    allure.dynamic.parameter("protocol", expectation["expected_protocol"])
    allure.dynamic.label("language", expectation["language"])
    run_voice_command(case_key, expectation, serial_client, audio_player)
