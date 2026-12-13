"""Bài nâng cao C: đo latency tự động (observer + lệnh voice-agent latency)."""

from __future__ import annotations

import json

import pytest

from voice_agent.cli import main
from voice_agent.latency import (
    LatencyTracker,
    expand_paths,
    load_latency_records,
    make_latency_observer,
    percentile,
    summarize,
)

S = 1_000_000_000  # 1 giây theo đồng hồ pipeline (ns)


def test_tracker_measures_user_stop_to_bot_start():
    t = LatencyTracker()
    t.vad_stopped(10 * S, stop_secs=0.2)
    t.user_stopped(10 * S + S // 2)
    record = t.bot_started(12 * S)
    assert record == {"turn": 1, "latency_s": 1.5, "perceived_s": 2.2, "vad_stop_secs": 0.2}


def test_bot_speaking_on_its_own_is_not_a_turn():
    """Câu chào hoặc câu nhắc khi im lặng không có người dùng hỏi trước → không đo."""
    t = LatencyTracker()
    assert t.bot_started(5 * S) is None
    t.user_stopped(6 * S)
    assert t.bot_started(7 * S)["turn"] == 1
    # BotStartedSpeakingFrame được phát hai chiều: bản thứ hai không được đếm thêm lượt.
    assert t.bot_started(7 * S + 1) is None


def test_hesitation_uses_last_user_stop():
    t = LatencyTracker()
    t.user_stopped(1 * S)
    t.user_stopped(3 * S)
    assert t.bot_started(4 * S)["latency_s"] == 1.0


def test_without_vad_frame_only_pipeline_latency():
    t = LatencyTracker()
    t.user_stopped(1 * S)
    record = t.bot_started(2 * S)
    assert "perceived_s" not in record and record["latency_s"] == 1.0


def test_percentile_nearest_rank():
    values = [float(v) for v in range(1, 11)]
    assert percentile(values, 90) == 9.0
    assert percentile(values, 50) == 5.0
    assert percentile([2.0], 90) == 2.0
    with pytest.raises(ValueError):
        percentile([], 90)


def test_summarize():
    stats = summarize([1.0, 2.0, 3.0, 4.0])
    assert stats.count == 4 and stats.mean == 2.5 and stats.p90 == 4.0
    assert summarize([]) is None


def _write_log(path, rows, junk=False):
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    if junk:
        lines.insert(1, "{not json")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_load_records_skips_bad_lines_and_reads_config(tmp_path):
    log = tmp_path / "transcript-abc.jsonl"
    _write_log(
        log,
        [
            {"role": "config", "text": "session_start", "vad": "stop_secs=0.6"},
            {"role": "user", "text": "xin chào"},
            {"role": "latency", "text": "1.2s", "turn": 1, "latency_s": 1.2, "perceived_s": 1.9},
        ],
        junk=True,
    )
    session = load_latency_records(log)
    assert session.config == {"vad": "stop_secs=0.6"}
    assert session.values("latency_s") == [1.2]
    assert session.values("perceived_s") == [1.9]


def test_expand_paths_handles_globs_itself(tmp_path):
    for name in ("transcript-a.jsonl", "transcript-b.jsonl", "other.txt"):
        (tmp_path / name).write_text("", encoding="utf-8")
    found = expand_paths([str(tmp_path / "transcript-*.jsonl")])
    assert [p.name for p in found] == ["transcript-a.jsonl", "transcript-b.jsonl"]
    assert expand_paths([str(tmp_path / "missing-*.jsonl")]) == []


def test_cli_latency_prints_mean_and_p90(tmp_path, capsys):
    log = tmp_path / "transcript-s1.jsonl"
    rows = [
        {"role": "latency", "turn": i, "latency_s": v, "perceived_s": v + 0.5}
        for i, v in enumerate([1.0, 2.0, 3.0], start=1)
    ]
    _write_log(log, rows)
    assert main(["latency", str(log)]) == 0
    out = capsys.readouterr().out
    assert "TB=2.00s" in out and "p90=3.00s" in out
    assert "TB=2.50s" in out  # perceived


def test_cli_latency_without_data_fails_clearly(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "none-*.jsonl")]) == 1
    assert "Không tìm thấy transcript" in capsys.readouterr().out


async def test_observer_reacts_to_pipecat_frames():
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection

    got = []
    observer = make_latency_observer(got.append)
    assert observer.observe_every_push is False

    def push(frame, ts):
        return FramePushed(
            source=None,
            destination=None,
            frame=frame,
            direction=FrameDirection.DOWNSTREAM,
            timestamp=ts,
        )

    await observer.on_push_frame(push(VADUserStoppedSpeakingFrame(stop_secs=0.2), 1 * S))
    await observer.on_push_frame(push(UserStoppedSpeakingFrame(), 1 * S + S // 5))
    await observer.on_push_frame(push(BotStartedSpeakingFrame(), 2 * S))
    assert got == [{"turn": 1, "latency_s": 0.8, "perceived_s": 1.2, "vad_stop_secs": 0.2}]


def test_discard_drops_pending_turn_before_idle_prompt():
    """Người dùng nói nhưng STT không ra chữ → bot im; câu nhắc im lặng sau đó không phải 1 lượt."""
    t = LatencyTracker()
    t.vad_stopped(1 * S, 0.2)
    t.user_stopped(1 * S)
    t.discard()
    assert t.bot_started(16 * S) is None


def test_loader_skips_latency_right_after_idle_prompt(tmp_path):
    log = tmp_path / "transcript-old.jsonl"
    _write_log(
        log,
        [
            {"role": "assistant", "text": "Bạn còn câu hỏi nào không?", "idle": "prompt"},
            {"role": "latency", "text": "15s", "turn": 1, "latency_s": 15.2},
            {"role": "user", "text": "cho mình hỏi"},
            {"role": "latency", "text": "1.8s", "turn": 2, "latency_s": 1.8},
        ],
    )
    assert load_latency_records(log).values("latency_s") == [1.8]
