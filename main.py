from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pytest

from common1 import logger
from common1.config_loader import load_expectations


ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_ALLURE_DIR = "results/allure-results"

SUITE_PATHS = {
    "voice": "testcases/voice/test_voice_commands.py",
    "touch": "testcases/touch/test_touch_feedback.py",
    "offline": "testcases/test_log_parser_offline.py",
    "all": "testcases",
}

SUITE_NAMES = {
    "voice": "语音测试",
    "touch": "触摸测试",
    "offline": "离线日志解析测试",
    "all": "全部测试",
}


def main() -> int:
    args = parse_args()
    suite = args.suite
    case_key = args.case
    serial_port = args.serial_port
    baudrate = args.baudrate

    if suite is None:
        suite = prompt_suite()

    if case_key is None and suite in {"voice", "touch"} and args.interactive_case:
        case_key = prompt_case(suite)

    pytest_args = build_pytest_args(
        suite=suite,
        case_key=case_key,
        serial_port=serial_port,
        baudrate=baudrate,
        allure_dir=args.allure_dir,
        verbose=args.verbose,
        language=args.language,
        protocol=args.protocol,
        category=args.category,
    )

    logger.info("主入口启动测试: suite=%s, case=%s, pytest_args=%s", suite, case_key, pytest_args)
    print(f"即将执行: {SUITE_NAMES[suite]}")
    if case_key:
        print(f"用例筛选: {case_key}")
    if serial_port:
        print(f"串口配置: {serial_port}, baudrate={baudrate}")
    print(f"Allure结果目录: {args.allure_dir}")
    print("pytest参数:", " ".join(pytest_args))

    exit_code = pytest.main(pytest_args)
    logger.info("主入口测试执行结束: suite=%s, case=%s, exit_code=%s", suite, case_key, exit_code)
    return int(exit_code)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Meta2026 自动化测试主入口")
    parser.add_argument(
        "--suite",
        choices=sorted(SUITE_PATHS),
        help="测试类型: voice=语音测试, touch=触摸测试, offline=离线日志解析, all=全部测试",
    )
    parser.add_argument("--case", help="pytest -k 筛选用例，例如 hi_meta 或 touch_head_short")
    parser.add_argument("--serial-port", help="实机串口号，例如 COM6")
    parser.add_argument("--baudrate", default="115200", help="串口波特率，默认 115200")
    parser.add_argument("--allure-dir", default=DEFAULT_ALLURE_DIR, help="Allure结果输出目录")
    parser.add_argument("--verbose", action="store_true", help="使用 pytest -v 输出")
    parser.add_argument(
        "--no-interactive-case",
        action="store_false",
        dest="interactive_case",
        help="交互模式下不询问具体 case，直接运行整个 suite",
    )
    parser.add_argument("--language", choices=("zh", "en"), help="Filter Chinese or English voice cases")
    parser.add_argument("--protocol", help="Filter one voice protocol, for example '4F 01 01 01 30'")
    parser.add_argument(
        "--category",
        choices=("random_action", "stateful"),
        help="Filter random-action or stateful voice cases",
    )
    parser.set_defaults(interactive_case=True)
    return parser.parse_args()


def build_pytest_args(
    *,
    suite: str,
    case_key: str | None,
    serial_port: str | None,
    baudrate: str,
    allure_dir: str,
    verbose: bool,
    language: str | None = None,
    protocol: str | None = None,
    category: str | None = None,
) -> list[str]:
    target = SUITE_PATHS[suite]
    pytest_args = [target, f"--alluredir={allure_dir}"]

    if verbose:
        pytest_args.append("-v")
    else:
        pytest_args.append("-q")

    if case_key:
        pytest_args.extend(["-k", case_key])
    if serial_port:
        pytest_args.extend(["--metacat-serial-port", serial_port])
    if baudrate:
        pytest_args.extend(["--metacat-baudrate", baudrate])
    if language:
        pytest_args.extend(["--voice-language", language])
    if protocol:
        pytest_args.extend(["--voice-protocol", protocol])
    if category:
        pytest_args.extend(["-m", category])

    return pytest_args


def prompt_suite() -> str:
    print("\n请选择要执行的测试类型:")
    options = [
        ("1", "voice", "语音测试"),
        ("2", "touch", "触摸测试"),
        ("3", "offline", "离线日志解析测试"),
        ("4", "all", "全部测试"),
    ]
    for number, _, label in options:
        print(f"{number}. {label}")

    choice = input("请输入序号，默认 1: ").strip() or "1"
    for number, suite, _ in options:
        if choice == number:
            return suite
    print("输入无效，默认执行语音测试。")
    return "voice"


def prompt_case(suite: str) -> str | None:
    expectations_path = {
        "voice": "test_data/voice_expectations.yaml",
        "touch": "test_data/touch_expectations.yaml",
    }[suite]
    expectations = load_expectations(expectations_path)
    keys = list(expectations)

    print(f"\n可选{SUITE_NAMES[suite]}用例:")
    print("0. 全部")
    for index, key in enumerate(keys, start=1):
        display_name = expectations[key].get("display_name", key)
        print(f"{index}. {key} - {display_name}")

    choice = input("请输入序号或 case key，默认 0: ").strip()
    if not choice or choice == "0":
        return None
    if choice.isdigit():
        index = int(choice)
        if 1 <= index <= len(keys):
            return keys[index - 1]
    if choice in expectations:
        return choice

    print("输入无效，默认执行全部用例。")
    return None


if __name__ == "__main__":
    sys.exit(main())
