"""Учёт заявок технической поддержки: модель заявки и переходы состояний."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional


class Status(Enum):
    NEW = "новая"
    IN_PROGRESS = "в работе"
    RESOLVED = "решена"
    CLOSED = "закрыта"


# Допустимые переходы между состояниями заявки.
TRANSITIONS = {
    Status.NEW: {Status.IN_PROGRESS, Status.CLOSED},
    Status.IN_PROGRESS: {Status.RESOLVED},
    Status.RESOLVED: {Status.IN_PROGRESS, Status.CLOSED},
    Status.CLOSED: set(),
}


@dataclass
class Ticket:
    number: int
    subject: str
    created_at: datetime
    deadline: timedelta = timedelta(hours=8)
    status: Status = Status.NEW
    closed_at: Optional[datetime] = None
    history: list = field(default_factory=list)

    def move_to(self, new_status: Status, moment: datetime) -> None:
        """Переводит заявку в новое состояние, если переход допустим."""
        if new_status not in TRANSITIONS[self.status]:
            raise ValueError(
                f"Переход «{self.status.value}» -> «{new_status.value}» запрещён"
            )
        self.status = new_status
        self.history.append((moment, new_status))
        if new_status is Status.CLOSED:
            self.closed_at = moment

    def is_overdue(self, now: datetime) -> bool:
        """Проверяет, превышен ли срок обработки заявки."""
        end = self.closed_at or now
        return end - self.created_at > self.deadline


def mean_processing_hours(tickets: list) -> float:
    """Среднее время обработки закрытых заявок в часах, формула (2.1)."""
    closed = [t for t in tickets if t.closed_at is not None]
    if not closed:
        return 0.0
    total = sum((t.closed_at - t.created_at).total_seconds() for t in closed)
    return total / len(closed) / 3600


if __name__ == "__main__":
    start = datetime(2027, 3, 1, 9, 0)
    ticket = Ticket(number=1, subject="Не работает почта", created_at=start)
    ticket.move_to(Status.IN_PROGRESS, start + timedelta(minutes=20))
    ticket.move_to(Status.RESOLVED, start + timedelta(hours=2))
    ticket.move_to(Status.CLOSED, start + timedelta(hours=3))
    print(f"Среднее время обработки: {mean_processing_hours([ticket]):.1f} ч")
    print(f"Срок превышен: {ticket.is_overdue(start + timedelta(hours=3))}")
