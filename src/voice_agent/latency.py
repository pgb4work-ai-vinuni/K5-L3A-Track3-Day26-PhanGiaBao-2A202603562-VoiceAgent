"""Đo latency từng lượt: từ lúc người dùng ngừng nói đến lúc bot bắt đầu nói.

Phần lõi (``LatencyTracker``, ``summarize``, ``load_latency_records``) là Python thuần để test
offline. ``make_latency_observer`` chỉ là lớp mỏng nối vào Pipecat: một observer nhìn các
frame chạy qua pipeline mà không phải chèn processor mới.

Hai con số được ghi cho mỗi lượt (đơn vị giây):

- ``latency_s``: ``UserStoppedSpeakingFrame`` → ``BotStartedSpeakingFrame``. Đây là phần
  pipeline xử lý sau khi Pipecat đã quyết định người dùng nói xong (STT + LLM + tool + TTS).
- ``perceived_s``: tính từ lúc người dùng thật sự im lặng, tức thời điểm
  ``VADUserStoppedSpeakingFrame`` trừ đi ``stop_secs`` của VAD, đến ``BotStartedSpeakingFrame``.
  Số này gần với cảm nhận của người dùng hơn vì gồm cả thời gian chờ VAD và smart-turn.

Cả hai chưa gồm độ trễ mạng/WebRTC từ server tới loa của trình duyệt.
"""

from __future__ import annotations

import glob
import json
import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

NS_PER_SEC = 1_000_000_000


class LatencyTracker:
    """Ghép cặp sự kiện "người dùng ngừng nói" với "bot bắt đầu nói" theo đồng hồ pipeline (ns)."""

    def __init__(self) -> None:
        self.turn = 0
        self._user_stopped_ns: int | None = None
        self._vad_stopped_ns: int | None = None
        self._vad_stop_secs = 0.0

    def vad_stopped(self, ts_ns: int, stop_secs: float) -> None:
        self._vad_stopped_ns = ts_ns
        self._vad_stop_secs = max(0.0, float(stop_secs))

    def user_stopped(self, ts_ns: int) -> None:
        # Người dùng có thể ngập ngừng rồi nói tiếp: lấy lần ngừng nói cuối cùng.
        self._user_stopped_ns = ts_ns

    def discard(self) -> None:
        """Bỏ lượt đang chờ: bot sắp tự nói (vd. nhắc khi im lặng), không trả lời ai."""
        self._user_stopped_ns = None
        self._vad_stopped_ns = None

    def bot_started(self, ts_ns: int) -> dict[str, Any] | None:
        """Trả về số đo của lượt vừa xong, hoặc None nếu bot tự nói (câu chào, nhắc im lặng)."""
        user_ns, vad_ns, stop_secs = (
            self._user_stopped_ns,
            self._vad_stopped_ns,
            self._vad_stop_secs,
        )
        self._user_stopped_ns = None
        self._vad_stopped_ns = None
        if user_ns is None or ts_ns < user_ns:
            return None
        self.turn += 1
        record: dict[str, Any] = {
            "turn": self.turn,
            "latency_s": round((ts_ns - user_ns) / NS_PER_SEC, 3),
        }
        if vad_ns is not None and vad_ns <= ts_ns:
            record["perceived_s"] = round((ts_ns - vad_ns) / NS_PER_SEC + stop_secs, 3)
            record["vad_stop_secs"] = stop_secs
        return record


def percentile(values: list[float], pct: float) -> float:
    """Percentile kiểu nearest-rank (p90 của 10 giá trị là giá trị lớn thứ 9)."""
    if not values:
        raise ValueError("percentile của danh sách rỗng")
    ordered = sorted(values)
    rank = max(1, math.ceil(pct / 100 * len(ordered)))
    return ordered[rank - 1]


@dataclass(frozen=True)
class LatencySummary:
    count: int
    mean: float
    p50: float
    p90: float
    minimum: float
    maximum: float


def summarize(values: Iterable[float]) -> LatencySummary | None:
    data = [float(v) for v in values]
    if not data:
        return None
    return LatencySummary(
        count=len(data),
        mean=sum(data) / len(data),
        p50=percentile(data, 50),
        p90=percentile(data, 90),
        minimum=min(data),
        maximum=max(data),
    )


@dataclass
class SessionLatency:
    path: Path
    config: dict[str, Any]
    records: list[dict[str, Any]]

    def values(self, key: str) -> list[float]:
        return [r[key] for r in self.records if isinstance(r.get(key), int | float)]


def expand_paths(patterns: Iterable[str]) -> list[Path]:
    """Tự mở rộng glob (PowerShell không mở rộng ``logs/transcript-*.jsonl`` hộ ta)."""
    found: list[Path] = []
    for pattern in patterns:
        matches = sorted(glob.glob(str(pattern))) or ([pattern] if Path(pattern).is_file() else [])
        found.extend(Path(m) for m in matches)
    return list(dict.fromkeys(found))


def load_latency_records(path: Path) -> SessionLatency:
    """Đọc một transcript JSONL; bỏ qua dòng hỏng thay vì crash."""
    config: dict[str, Any] = {}
    records: list[dict[str, Any]] = []
    after_idle_prompt = False
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(row, dict):
            continue
        role = row.get("role")
        if role == "config":
            config = {k: v for k, v in row.items() if k not in ("ts", "session", "role", "text")}
        elif role == "latency":
            # Transcript cũ (trước khi có discard): lượt ngay sau câu nhắc im lặng là bot tự nói,
            # không phải trả lời người dùng → không tính.
            if not after_idle_prompt:
                records.append(row)
            after_idle_prompt = False
        elif role == "user":
            after_idle_prompt = False
        elif role == "assistant" and row.get("idle"):
            after_idle_prompt = True
    return SessionLatency(path=path, config=config, records=records)


def make_latency_observer(on_record: Callable[[dict[str, Any]], None]):
    """Observer Pipecat gọi ``on_record`` sau mỗi lượt đo được."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import BaseObserver, FramePushed

    class LatencyObserver(BaseObserver):
        def __init__(self) -> None:
            # Mỗi frame chỉ cần thấy một lần (lần push đầu tiên).
            super().__init__(observe_every_push=False)
            self.tracker = LatencyTracker()

        async def on_push_frame(self, data: FramePushed) -> None:
            frame = data.frame
            if isinstance(frame, VADUserStoppedSpeakingFrame):
                self.tracker.vad_stopped(data.timestamp, frame.stop_secs)
            elif isinstance(frame, UserStoppedSpeakingFrame):
                self.tracker.user_stopped(data.timestamp)
            elif isinstance(frame, BotStartedSpeakingFrame):
                record = self.tracker.bot_started(data.timestamp)
                if record:
                    on_record(record)

    return LatencyObserver()
