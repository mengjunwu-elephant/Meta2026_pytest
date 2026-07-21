from __future__ import annotations

import re
import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Pattern

from common1 import logger


@dataclass(frozen=True)
class SerialLine:
    timestamp: float
    text: str


class SerialClient:
    def __init__(
        self,
        port: str,
        baudrate: int = 115200,
        encoding: str = "utf-8",
        read_timeout: float = 0.1,
        max_lines: int = 5000,
    ) -> None:
        self.port = port
        self.baudrate = baudrate
        self.encoding = encoding
        self.read_timeout = read_timeout
        self._serial = None
        self._lines: deque[SerialLine] = deque(maxlen=max_lines)
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def open(self) -> None:
        import serial

        logger.info("打开串口: port=%s, baudrate=%s, timeout=%s", self.port, self.baudrate, self.read_timeout)
        self._serial = serial.Serial(port=self.port, baudrate=self.baudrate, timeout=self.read_timeout)
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()
        logger.info("串口读取线程已启动: %s", self.port)

    def close(self) -> None:
        logger.info("关闭串口: %s", self.port)
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1)
        if self._serial is not None and self._serial.is_open:
            self._serial.close()

    def clear_buffer(self) -> None:
        with self._lock:
            self._lines.clear()
        if self._serial is not None:
            self._serial.reset_input_buffer()
        logger.info("串口缓存已清空: %s", self.port)

    def wait_for(self, pattern: str | Pattern[str], timeout_sec: float) -> SerialLine:
        compiled = re.compile(pattern, re.IGNORECASE) if isinstance(pattern, str) else pattern
        logger.info("等待串口日志匹配: pattern=%s, timeout=%ss", compiled.pattern, timeout_sec)
        start = time.monotonic()
        seen_index = 0
        while time.monotonic() - start <= timeout_sec:
            with self._lock:
                snapshot = list(self._lines)
            for line in snapshot[seen_index:]:
                if compiled.search(line.text):
                    logger.info("串口日志匹配成功: %s", line.text)
                    return line
            seen_index = len(snapshot)
            time.sleep(0.05)
        logger.error("串口日志匹配超时: pattern=%s, timeout=%ss", compiled.pattern, timeout_sec)
        raise TimeoutError(f"Serial pattern not found in {timeout_sec}s: {compiled.pattern}")

    def collect_for(self, seconds: float, include_since: float | None = None) -> str:
        logger.info("开始收集串口日志窗口: seconds=%s", seconds)
        if seconds > 0:
            time.sleep(seconds)
        with self._lock:
            lines = list(self._lines)
        if include_since is not None:
            lines = [line for line in lines if line.timestamp >= include_since]
        logger.info("串口日志窗口收集完成: lines=%s", len(lines))
        return "\n".join(line.text for line in lines)

    def collect_until_idle(
        self,
        *,
        include_since: float,
        idle_sec: float = 1.5,
        max_sec: float = 20.0,
        min_sec: float = 3.0,
    ) -> str:
        """Collect a response until the serial stream becomes quiet or reaches its deadline."""
        logger.info(
            "Collecting serial response: idle=%ss, max=%ss, min=%ss",
            idle_sec,
            max_sec,
            min_sec,
        )
        start = time.monotonic()
        last_change = start
        previous_count = -1
        while True:
            now = time.monotonic()
            with self._lock:
                count = sum(1 for line in self._lines if line.timestamp >= include_since)
            if count != previous_count:
                previous_count = count
                last_change = now
            if now - start >= max_sec:
                break
            if now - start >= min_sec and now - last_change >= idle_sec:
                break
            time.sleep(0.05)

        with self._lock:
            lines = [line for line in self._lines if line.timestamp >= include_since]
        logger.info("Serial response collection completed: lines=%s", len(lines))
        return "\n".join(line.text for line in lines)

    def recent_text(self, seconds: float) -> str:
        since = time.monotonic() - seconds
        with self._lock:
            lines = [line for line in self._lines if line.timestamp >= since]
        return "\n".join(line.text for line in lines)

    def _read_loop(self) -> None:
        assert self._serial is not None
        while not self._stop_event.is_set():
            raw = self._serial.readline()
            if not raw:
                continue
            text = raw.decode(self.encoding, errors="replace").rstrip("\r\n")
            with self._lock:
                self._lines.append(SerialLine(time.monotonic(), text))
            logger.debug("串口接收: %s", text)
