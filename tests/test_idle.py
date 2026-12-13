"""Bài nâng cao D: xử lý im lặng và kết thúc hội thoại."""

from __future__ import annotations

import pytest

from voice_agent.config import ConfigError, load_config
from voice_agent.idle import IdleAction, IdlePolicy, idle_message


def test_first_idle_prompts_second_ends():
    policy = IdlePolicy(max_prompts=1)
    assert policy.on_idle() is IdleAction.PROMPT
    assert policy.on_idle() is IdleAction.END


def test_user_speaking_resets_the_count():
    policy = IdlePolicy()
    policy.on_idle()
    policy.on_user_activity()
    assert policy.on_idle() is IdleAction.PROMPT


def test_zero_prompts_ends_immediately():
    assert IdlePolicy(max_prompts=0).on_idle() is IdleAction.END
    with pytest.raises(ValueError):
        IdlePolicy(max_prompts=-1)


def test_messages_follow_language():
    assert idle_message(IdleAction.PROMPT, "vi") == "Bạn còn câu hỏi nào không?"
    assert "Hẹn gặp lại" in idle_message(IdleAction.END, "vi")
    assert idle_message(IdleAction.PROMPT, "fr") == idle_message(IdleAction.PROMPT, "en")


def test_idle_timeout_config(base_env):
    assert load_config(base_env).user_idle_timeout == 0.0  # mặc định tắt
    cfg = load_config({**base_env, "USER_IDLE_TIMEOUT": "15"})
    cfg.validate()
    assert cfg.user_idle_timeout == 15.0
    with pytest.raises(ConfigError, match="USER_IDLE_TIMEOUT"):
        load_config({**base_env, "USER_IDLE_TIMEOUT": "-1"}).validate()
    with pytest.raises(ConfigError, match="USER_IDLE_TIMEOUT"):
        load_config({**base_env, "USER_IDLE_TIMEOUT": "abc"})


def test_public_summary_never_contains_keys(base_env):
    data = load_config(base_env).public_summary()
    assert not any("API_KEY" in k for k in data)
    assert "sk-test" not in str(data)
