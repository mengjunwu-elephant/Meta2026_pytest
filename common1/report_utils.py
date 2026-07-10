from __future__ import annotations

import json
from typing import Any

try:
    import allure
except Exception:
    allure = None


class null_step:
    def __init__(self, _title: str) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


def step(title: str):
    if allure is None:
        return null_step(title)
    return allure.step(title)


def attach_text(name: str, content: str) -> None:
    if allure is None:
        return
    allure.attach(content, name=name, attachment_type=allure.attachment_type.TEXT)


def attach_json(name: str, content: dict[str, Any]) -> None:
    if allure is None:
        return
    allure.attach(
        json.dumps(content, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )
