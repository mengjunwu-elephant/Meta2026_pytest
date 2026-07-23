from __future__ import annotations

from collections.abc import Callable
from typing import Any

import allure
import pytest

from common1.config_loader import load_expectations
from common1.voice_command_runner import run_voice_command


VOICE_EXPECTATIONS = load_expectations("test_data/voice_expectations.yaml")


def _run_voice_case(
    case_key: str,
    voice_expectations: dict[str, dict[str, Any]],
    serial_client: Any,
    audio_player: Any,
) -> None:
    expectation = voice_expectations[case_key]
    language_name = "英文" if expectation["language"] == "en" else "中文"
    allure.dynamic.story(language_name)
    allure.dynamic.title(f"{language_name}语音指令 - {expectation['display_name']}")
    allure.dynamic.parameter("case_key", case_key)
    allure.dynamic.parameter("language", expectation["language"])
    allure.dynamic.parameter("protocol", expectation["expected_protocol"])
    allure.dynamic.label("language", expectation["language"])
    run_voice_command(case_key, expectation, serial_client, audio_player)


def _create_voice_test(
    case_key: str,
    expectation: dict[str, Any],
) -> Callable[..., None]:
    def voice_test(voice_expectations, serial_client, audio_player) -> None:
        _run_voice_case(case_key, voice_expectations, serial_client, audio_player)

    test_name = f"test_voice_{case_key}"
    voice_test.__name__ = test_name
    voice_test.__qualname__ = test_name
    voice_test.__doc__ = f"Run the standalone voice-command case: {case_key}."

    marked_test = pytest.mark.voice(voice_test)
    language_mark = (
        pytest.mark.language_en
        if expectation["language"] == "en"
        else pytest.mark.language_zh
    )
    marked_test = language_mark(marked_test)
    for tag in expectation.get("tags", []):
        if tag == "random_action":
            marked_test = pytest.mark.random_action(marked_test)
        elif tag == "stateful":
            marked_test = pytest.mark.stateful(marked_test)

    marked_test = allure.epic("Meta2026")(marked_test)
    marked_test = allure.feature("语音指令")(marked_test)
    setattr(marked_test, "_voice_case_key", case_key)
    return marked_test


for _case_key, _expectation in VOICE_EXPECTATIONS.items():
    globals()[f"test_voice_{_case_key}"] = _create_voice_test(_case_key, _expectation)

del _case_key, _expectation
