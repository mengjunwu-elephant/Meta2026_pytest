from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

from common1 import metacat_constants

try:
    import yaml
except Exception:
    yaml = None


ROOT_DIR = Path(__file__).resolve().parents[1]


def load_yaml(path: str | Path) -> dict[str, Any]:
    full_path = project_path(path)
    with full_path.open("r", encoding="utf-8") as fh:
        text = fh.read()
    if yaml is not None:
        data = yaml.safe_load(text) or {}
    else:
        data = _parse_simple_yaml(text)
    if not isinstance(data, dict):
        raise ValueError(f"YAML root must be a mapping: {full_path}")
    return data


def load_expectations(path: str | Path) -> dict[str, dict[str, Any]]:
    raw = load_yaml(path)
    return {key: _resolve_constants(resolve_expectation(raw, key)) for key in raw}


def resolve_expectation(data: dict[str, Any], key: str) -> dict[str, Any]:
    if key not in data:
        raise KeyError(f"Expectation not found: {key}")
    current = deepcopy(data[key])
    parent_key = current.pop("inherit_expectation", None)
    if parent_key:
        return _deep_merge(resolve_expectation(data, parent_key), current)
    return current


def project_path(path: str | Path) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return ROOT_DIR / p


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


def _parse_simple_yaml(text: str) -> dict[str, Any]:
    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]
    pending_key: tuple[int, dict[str, Any], str] | None = None

    for raw_line in text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()

        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]

        if line.startswith("- "):
            value_text = line[2:].strip()
            if not isinstance(parent, list):
                if pending_key is None:
                    raise ValueError(f"List item without list parent: {raw_line}")
                pending_indent, pending_parent, pending_name = pending_key
                if pending_indent != indent:
                    raise ValueError(f"Invalid list indentation: {raw_line}")
                new_list: list[Any] = []
                pending_parent[pending_name] = new_list
                stack.append((indent - 1, new_list))
                parent = new_list

            if ":" in value_text and not value_text.startswith(("'", '"')):
                key, value = value_text.split(":", 1)
                item: dict[str, Any] = {key.strip(): _parse_scalar(value.strip())}
                parent.append(item)
                stack.append((indent, item))
            else:
                parent.append(_parse_scalar(value_text))
            pending_key = None
            continue

        if ":" not in line:
            raise ValueError(f"Unsupported YAML line: {raw_line}")

        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not isinstance(parent, dict):
            raise ValueError(f"Mapping item under non-mapping parent: {raw_line}")

        if value:
            parent[key] = _parse_scalar(value)
            pending_key = None
        else:
            child: dict[str, Any] = {}
            parent[key] = child
            stack.append((indent, child))
            pending_key = (indent + 2, parent, key)

    return root


def _parse_scalar(value: str) -> Any:
    if value == "":
        return ""
    if value in {"true", "True"}:
        return True
    if value in {"false", "False"}:
        return False
    if value in {"null", "None", "~"}:
        return None
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return value


def _resolve_constants(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _resolve_constants(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_constants(item) for item in value]
    if isinstance(value, str) and hasattr(metacat_constants, value):
        return getattr(metacat_constants, value)
    return value
