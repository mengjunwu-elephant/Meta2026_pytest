from __future__ import annotations

import time
from pathlib import Path

from common1 import logger


class AudioPlayer:
    def __init__(self) -> None:
        self._pygame = None

    def init(self) -> None:
        if self._pygame is not None:
            return
        import pygame

        logger.info("初始化音频播放器 pygame.mixer")
        pygame.mixer.init()
        self._pygame = pygame

    def close(self) -> None:
        if self._pygame is not None:
            logger.info("关闭音频播放器 pygame.mixer")
            self._pygame.mixer.quit()
            self._pygame = None

    def play_and_wait(self, audio_path: str | Path, timeout_sec: float | None = None) -> None:
        path = Path(audio_path)
        if not path.is_file():
            logger.error("音频文件不存在: %s", path)
            raise FileNotFoundError(path)
        self.init()
        assert self._pygame is not None
        logger.info("开始播放音频: %s", path)
        self._pygame.mixer.music.load(str(path))
        self._pygame.mixer.music.play()

        start = time.monotonic()
        while self._pygame.mixer.music.get_busy():
            if timeout_sec is not None and time.monotonic() - start > timeout_sec:
                logger.error("音频播放超时: %s, timeout=%ss", path, timeout_sec)
                raise TimeoutError(f"Audio playback timeout: {path}")
            time.sleep(0.05)
        logger.info("音频播放完成: %s", path)
