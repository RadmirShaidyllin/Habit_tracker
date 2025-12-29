from pydantic import BaseModel, ConfigDict
from datetime import date

class HabitBase(BaseModel):
    title: str
    description: str | None = None

class HabitCreate(HabitBase):
    pass

class HabitRead(HabitBase):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)

class HabitStats(BaseModel):
    total_completed_days: int
    current_streak: int
    last_completed_day: date | None
    next_available_date: date
