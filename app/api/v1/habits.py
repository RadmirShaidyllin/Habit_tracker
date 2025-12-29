from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, timedelta

from app.db.session import get_db
from app.models.habit import Habit
from app.models.habit_log import HabitLog
from app.schemas.habit import HabitRead, HabitCreate, HabitStats
from app.api.deps import get_current_user

router = APIRouter(prefix="/habits", tags=["Habits"])


@router.post("/", response_model=HabitRead)
async def create_habit(h_in: HabitCreate, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    habit = Habit(**h_in.model_dump(), user_id=user.id)
    db.add(habit)
    await db.commit()
    await db.refresh(habit)
    return habit


@router.get("/", response_model=list[HabitRead])
async def list_habits(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Habit).where(Habit.user_id == user.id))
    return result.scalars().all()


@router.post("/{habit_id}/complete")
async def complete_habit(habit_id: int, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    habit = await db.get(Habit, habit_id)
    if not habit or habit.user_id != user.id:
        raise HTTPException(404, "Habit not found")

    today = date.today()
    log = HabitLog(habit_id=habit_id, date=today)
    db.add(log)
    try:
        await db.commit()
    except:
        await db.rollback()
        raise HTTPException(400, "Already completed today")
    return {"status": "ok"}


@router.get("/{habit_id}/stats", response_model=HabitStats)
async def get_stats(habit_id: int, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    habit = await db.get(Habit, habit_id)
    if not habit or habit.user_id != user.id:
        raise HTTPException(404, "Habit not found")

    result = await db.execute(
        select(HabitLog.date).where(HabitLog.habit_id == habit_id).order_by(HabitLog.date.desc())
    )
    dates = result.scalars().all()

    streak = 0
    today = date.today()
    if dates:
        curr = today if dates[0] == today else today - timedelta(days=1)
        for d in dates:
            if d == curr:
                streak += 1
                curr -= timedelta(days=1)
            elif d > curr:
                continue
            else:
                break

    return {
        "total_completed_days": len(dates),
        "current_streak": streak,
        "last_completed_day": dates[0] if dates else None,
        "next_available_date": today + timedelta(days=1) if (dates and dates[0] == today) else today
    }
