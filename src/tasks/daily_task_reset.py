from collections.abc import Callable, Iterable
from datetime import datetime, time, timedelta

from src.tasks.task import Task


DAILY_INTERVAL = timedelta(days=1)


class DailyTaskReset:
    """Resets daily completions and records streaks once per reset boundary."""

    def __init__(self, reset_time: Callable[[], time] = time, clock: Callable[[], datetime] = datetime.now):
        self._reset_time = reset_time
        self._clock = clock

    def reset(self, tasks: Iterable[Task]) -> bool:
        boundary = self._latest_boundary()
        changed = False
        for task in tasks:
            if self._reset_task(task, boundary):
                changed = True
        return changed

    def _latest_boundary(self) -> datetime:
        now = self._clock()
        boundary = datetime.combine(now.date(), self._reset_time())
        return boundary if now >= boundary else boundary - DAILY_INTERVAL

    def _reset_task(self, task: Task, boundary: datetime) -> bool:
        if not task.daily:
            return False
        previous = self._parse_time(task.last_daily_reset)
        if previous is not None and previous >= boundary:
            return False
        completed = self._parse_time(task.completed_at) if task.done else None
        completion_expired = task.done and (completed is None or completed < boundary)
        task.streak = self._next_streak(task.streak, completed, previous, boundary, completion_expired)
        if completion_expired:
            task.done = False
            task.completed_at = None
        task.last_daily_reset = boundary.strftime(Task.TIME_FORMAT)
        return True

    @staticmethod
    def _next_streak(streak: int, completed: datetime | None, previous: datetime | None,
                     boundary: datetime, completion_expired: bool) -> int:
        previous_boundary = boundary - DAILY_INTERVAL
        if completed is not None and previous_boundary <= completed < boundary:
            consecutive = previous is None or previous >= previous_boundary
            return min(Task.MAX_STREAK, streak + 1) if consecutive else 1
        return 0 if previous is not None or completion_expired else streak

    @staticmethod
    def _parse_time(value: str | None) -> datetime | None:
        try:
            return datetime.strptime(value, Task.TIME_FORMAT)
        except (TypeError, ValueError):
            return None
