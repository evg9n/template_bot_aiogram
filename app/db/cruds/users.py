import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.models.users import User


logger = logging.getLogger(__name__)


async def create_user(session: AsyncSession, user_id: int, phone_number: str,
                      first_name: str = None, username: str = None) -> User:
    user = User(
        user_id=user_id,
        phone_number=phone_number,
        first_name=first_name,
        username=username
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def get_user(session: AsyncSession, user_id: int) -> User:
    result = await session.execute(select(User).where(User.user_id == user_id))
    return result.scalar_one_or_none()


async def get_all_active_users(session: AsyncSession) -> list[User]:
    result = await session.execute(select(User).where(User.is_active == True))
    return result.scalars().all()


async def deactivate_user(session: AsyncSession, user_id: int):
    user = await get_user(session, user_id)
    if user:
        user.is_active = False
        await session.commit()


async def export_users(session: AsyncSession) -> list[dict]:
    result = await session.execute(select(User))
    users = result.scalars().all()

    return [
        {
            "user_id": user.user_id,
            "phone_number": user.phone_number,
            "first_name": user.first_name,
            "username": user.username,
            "is_active": user.is_active,
            "registered_at": user.registered_at.strftime("%Y-%m-%d %H:%M:%S")
        }
        for user in users
    ]


async def get_stats(session: AsyncSession) -> dict:
    total = await session.execute(select(func.count(User.id)))
    total_count = total.scalar()

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())

    new_today = await session.execute(
        select(func.count(User.id)).where(User.registered_at >= today_start)
    )
    new_today_count = new_today.scalar()

    return {
        "total": total_count,
        "new_today": new_today_count
    }