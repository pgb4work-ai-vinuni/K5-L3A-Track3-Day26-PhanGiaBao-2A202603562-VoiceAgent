"""Xử lý khi người dùng im lặng lâu: lần đầu hỏi lại, lần hai chào và kết thúc phiên.

Logic thuần Python để test offline; ``bot.py`` nối nó với sự kiện ``on_user_turn_idle``
của user aggregator (Pipecat chỉ bắn sự kiện này sau ``USER_IDLE_TIMEOUT`` giây im lặng,
khi đang tới lượt người dùng).
"""

from __future__ import annotations

from enum import Enum

IDLE_PROMPT = {
    "vi": "Bạn còn câu hỏi nào không?",
    "en": "Do you have any other questions?",
}
IDLE_GOODBYE = {
    "vi": "Cảm ơn bạn đã trò chuyện. Hẹn gặp lại bạn nhé!",
    "en": "Thanks for chatting. Goodbye!",
}


class IdleAction(Enum):
    PROMPT = "prompt"
    END = "end"


class IdlePolicy:
    """Đếm số lần im lặng liên tiếp; người dùng nói lại thì đếm từ đầu."""

    def __init__(self, max_prompts: int = 1) -> None:
        if max_prompts < 0:
            raise ValueError("max_prompts phải >= 0")
        self.max_prompts = max_prompts
        self.idle_count = 0

    def on_idle(self) -> IdleAction:
        self.idle_count += 1
        return IdleAction.PROMPT if self.idle_count <= self.max_prompts else IdleAction.END

    def on_user_activity(self) -> None:
        self.idle_count = 0


def idle_message(action: IdleAction, language: str) -> str:
    table = IDLE_PROMPT if action is IdleAction.PROMPT else IDLE_GOODBYE
    return table.get(language, table["en"])
