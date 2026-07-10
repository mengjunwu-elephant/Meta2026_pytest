#!/usr/bin/env python3
"""唤醒词循环测试：每 5 秒播放音频，监听 SSCom 日志匹配，Ctrl+C 导出 Excel。"""

from __future__ import annotations

import queue
import re
import sys
import threading
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pygame
from openpyxl import Workbook

# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
AUDIO_FILE = SCRIPT_DIR / "metacat_中文唤醒词测试文件.mp3"
LOG_FILE = SCRIPT_DIR / "log.log"
RESULTS_DIR = SCRIPT_DIR / "results"

MATCH_PATTERN = re.compile(r"4F\s*00\s*01\s*01\s*5B", re.IGNORECASE)
INTERVAL_SEC = 5
TIMEOUT_SEC = 3
LOG_POLL_INTERVAL = 0.05


@dataclass
class MatchEvent:
    wall_time: datetime
    line: str


@dataclass
class RoundResult:
    round_num: int
    play_time: datetime
    match_time: datetime | None
    success: bool
    latency_ms: float | None


class LogWatcher(threading.Thread):
    """实时 tail 日志文件，将匹配行放入队列。"""

    def __init__(self, log_path: Path, match_queue: queue.Queue[MatchEvent]) -> None:
        super().__init__(daemon=True)
        self.log_path = log_path
        self.match_queue = match_queue
        self._stop_event = threading.Event()

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            if not self.log_path.exists():
                time.sleep(0.2)
                continue

            try:
                self._tail_file()
            except OSError:
                time.sleep(0.2)

    def _tail_file(self) -> None:
        with self.log_path.open("r", encoding="utf-8", errors="replace") as fh:
            fh.seek(0, 2)
            while not self._stop_event.is_set():
                line = fh.readline()
                if not line:
                    time.sleep(LOG_POLL_INTERVAL)
                    if not self.log_path.exists():
                        break
                    try:
                        if fh.tell() > self.log_path.stat().st_size:
                            break
                    except OSError:
                        break
                    continue

                if MATCH_PATTERN.search(line):
                    self.match_queue.put(
                        MatchEvent(wall_time=datetime.now(), line=line.rstrip("\n\r"))
                    )


def wait_for_match(
    match_queue: queue.Queue[MatchEvent],
    play_start: datetime,
    timeout_sec: float,
) -> MatchEvent | None:
    """等待播放时刻之后、超时窗口内的第一条匹配。"""
    deadline = time.monotonic() + timeout_sec

    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break

        try:
            event = match_queue.get(timeout=min(remaining, LOG_POLL_INTERVAL))
        except queue.Empty:
            continue

        if event.wall_time >= play_start:
            return event

    return None


def play_audio() -> None:
    pygame.mixer.music.load(str(AUDIO_FILE))
    pygame.mixer.music.play()


def export_excel(results: list[RoundResult], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "明细"
    ws.append(["轮次", "播放时间", "匹配时间", "是否成功", "响应延迟(ms)"])

    for row in results:
        ws.append(
            [
                row.round_num,
                row.play_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                row.match_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] if row.match_time else "",
                "成功" if row.success else "失败",
                round(row.latency_ms, 1) if row.latency_ms is not None else "",
            ]
        )

    wb.save(output_path)


def print_summary(results: list[RoundResult]) -> None:
    if not results:
        print("无测试数据。")
        return

    success_count = sum(1 for r in results if r.success)
    latencies = [r.latency_ms for r in results if r.latency_ms is not None]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0

    print(f"\n汇总: 总轮次 {len(results)}, 成功 {success_count}, "
          f"失败 {len(results) - success_count}, "
          f"成功率 {success_count / len(results) * 100:.1f}%")
    if latencies:
        print(f"平均响应延迟: {avg_latency:.1f} ms")


def run_test() -> list[RoundResult]:
    if not AUDIO_FILE.exists():
        print(f"错误: 找不到音频文件 {AUDIO_FILE}")
        sys.exit(1)

    if not LOG_FILE.exists():
        print(f"警告: 日志文件尚未存在，等待 SSCom 创建: {LOG_FILE}")
        while not LOG_FILE.exists():
            time.sleep(0.5)

    match_queue: queue.Queue[MatchEvent] = queue.Queue()
    watcher = LogWatcher(LOG_FILE, match_queue)
    watcher.start()

    pygame.mixer.init()
    results: list[RoundResult] = []
    round_num = 0

    print("唤醒词测试已启动。按 Ctrl+C 停止并导出 Excel。")
    print(f"音频: {AUDIO_FILE.name}")
    print(f"日志: {LOG_FILE}")
    print(f"间隔 {INTERVAL_SEC}s, 超时 {TIMEOUT_SEC}s, 匹配模式: 4F 00 01 01 5B\n")

    try:
        while True:
            round_num += 1
            play_start = datetime.now()
            play_audio()

            match = wait_for_match(match_queue, play_start, TIMEOUT_SEC)

            if match:
                latency_ms = (match.wall_time - play_start).total_seconds() * 1000
                result = RoundResult(
                    round_num=round_num,
                    play_time=play_start,
                    match_time=match.wall_time,
                    success=True,
                    latency_ms=latency_ms,
                )
                print(f"第 {round_num} 轮 SUCCESS  延迟 {latency_ms:.1f} ms")
            else:
                result = RoundResult(
                    round_num=round_num,
                    play_time=play_start,
                    match_time=None,
                    success=False,
                    latency_ms=None,
                )
                print(f"第 {round_num} 轮 FAIL     超时 {TIMEOUT_SEC}s")

            results.append(result)

            elapsed = (datetime.now() - play_start).total_seconds()
            sleep_sec = max(0, INTERVAL_SEC - elapsed)
            if sleep_sec > 0:
                time.sleep(sleep_sec)

    except KeyboardInterrupt:
        print("\n收到停止信号，正在导出结果...")
    finally:
        watcher.stop()
        pygame.mixer.quit()

    return results


def main() -> None:
    results = run_test()

    if not results:
        print("未产生任何测试轮次，跳过 Excel 导出。")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = RESULTS_DIR / f"wake_test_{timestamp}.xlsx"
    export_excel(results, output_path)
    print_summary(results)
    print(f"\nExcel 已保存: {output_path}")


if __name__ == "__main__":
    main()
