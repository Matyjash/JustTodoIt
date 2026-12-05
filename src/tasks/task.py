from datetime import datetime
from typing import Optional


class Task:
    MAX_TITLE_LENGTH = 150
    MAX_STREAK = 999
    TIME_FORMAT = "%Y-%m-%d %H:%M"

    def __init__(
        self,
        text: str,
        done: bool = False,
        created_at: Optional[str] = None,
        completed_at: Optional[str] = None,
        order: Optional[int] = None,
        daily: bool = False,
        uri: str = "",
        streak: int = 0,
        last_daily_reset: Optional[str] = None,
    ):
        self.text = text
        self.daily = daily
        self.streak = max(0, min(self.MAX_STREAK, int(streak)))
        self.last_daily_reset = last_daily_reset
        self.uri = uri
        self.done = done
        self.created_at = created_at if created_at else datetime.now().strftime(Task.TIME_FORMAT)
        self.completed_at = completed_at
        self.order = int(order) if order is not None else 0

    def toggle(self):
        self.done = not self.done
        if self.done:
            self.completed_at = datetime.now().strftime(Task.TIME_FORMAT)
        else:
            self.completed_at = None

    def __repr__(self):
        return f"Task(text='{self.text}', done={self.done}, order={self.order})"
