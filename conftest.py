from __future__ import annotations

import os
from pathlib import Path

import pytest

from common1 import logger
from common1.audio_player import AudioPlayer
from common1.config_loader import load_expectations
from common1.report_utils import attach_text
from common1.serial_client import SerialClient


LOG_FILE = Path("results") / "metacat.log"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--metacat-serial-port", action="store", default=None)
    parser.addoption("--metacat-baudrate", action="store", default="115200")


@pytest.fixture(autouse=True)
def case_runtime_log(request: pytest.FixtureRequest):
    logger.info("开始执行测试用例: %s", request.node.nodeid)
    yield
    logger.info("结束执行测试用例: %s", request.node.nodeid)
    if LOG_FILE.is_file():
        log_text = LOG_FILE.read_text(encoding="utf-8", errors="replace")
        attach_text("运行日志尾部", "\n".join(log_text.splitlines()[-80:]))


@pytest.fixture(scope="session")
def voice_expectations() -> dict:
    logger.info("加载语音指令期望配置: test_data/voice_expectations.yaml")
    return load_expectations("test_data/voice_expectations.yaml")


@pytest.fixture(scope="session")
def touch_expectations() -> dict:
    logger.info("加载触摸反馈期望配置: test_data/touch_expectations.yaml")
    return load_expectations("test_data/touch_expectations.yaml")


@pytest.fixture
def audio_player() -> AudioPlayer:
    logger.info("创建音频播放器 fixture")
    player = AudioPlayer()
    yield player
    player.close()
    logger.info("音频播放器 fixture 已释放")


@pytest.fixture
def serial_client(request: pytest.FixtureRequest) -> SerialClient:
    port = request.config.getoption("--metacat-serial-port") or os.getenv("METACAT_SERIAL_PORT")
    if not port:
        logger.warning("未配置串口，跳过实机用例: node=%s", request.node.nodeid)
        pytest.skip("Set --metacat-serial-port or METACAT_SERIAL_PORT to run hardware tests.")

    baudrate = int(
        request.config.getoption("--metacat-baudrate")
        or os.getenv("METACAT_BAUDRATE", "115200")
    )
    client = SerialClient(port=port, baudrate=baudrate)
    try:
        logger.info("准备打开实机串口: port=%s, baudrate=%s, node=%s", port, baudrate, request.node.nodeid)
        client.open()
    except Exception as exc:
        logger.exception("打开串口失败: port=%s, baudrate=%s", port, baudrate)
        pytest.skip(f"Unable to open serial port {port}: {exc}")
    yield client
    client.close()
    logger.info("实机串口 fixture 已释放: port=%s, node=%s", port, request.node.nodeid)
