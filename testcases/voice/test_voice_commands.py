from __future__ import annotations

import allure
import pytest

from common1.voice_command_runner import run_voice_command


VOICE_CASE_KEYS = [
    "hello_meta",
    "hi_meta",
]


@allure.epic("Meta2026")
@allure.feature("语音指令")
@pytest.mark.parametrize("case_key", VOICE_CASE_KEYS, ids=VOICE_CASE_KEYS)
def test_voice_command(case_key, voice_expectations, serial_client, audio_player):
    expectation = voice_expectations[case_key]
    allure.dynamic.story(expectation["display_name"])
    allure.dynamic.title(f"语音指令-{expectation['display_name']}")
    run_voice_command(case_key, expectation, serial_client, audio_player)
