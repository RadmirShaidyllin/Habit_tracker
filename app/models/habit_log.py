from datetime import date
from sqlalchemy import ForeignKey, Date, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class HabitLog(Base):
    __tablename__ = 'habit_logs'

    id: Mapped[int] = mapped_column(primary_key=True)
    habit_id: Mapped[int] = mapped_column(ForeignKey('habits.id', ondelete='CASCADE'))
    date: Mapped[date] = mapped_column(Date, default=date.today)

    habit: Mapped["Habit"] = relationship(back_populates="logs")

    __table_args__ = (
        UniqueConstraint('habit_id', 'date', name='uq_habit_day'),
    )
