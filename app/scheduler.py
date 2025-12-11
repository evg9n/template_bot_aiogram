import logging
from datetime import datetime

from constants import constants

from aiogram.exceptions import TelegramForbiddenError
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import pytz

from app.db.cruds.users import get_all_active_users, deactivate_user
from app.db.database import async_session

logger = logging.getLogger(__name__)


async def check_lunch(bot):
    """Проверка и отправка запланированных рассылок"""
    logger.info("Проверка обеда...")

    async with async_session() as session:
        # Получаем рассылки, которые нужно отправить
        now = datetime.now().time()
        lunch_start = now.replace(hour=13, minute=0, second=0, microsecond=0)
        lunch_end = now.replace(hour=14, minute=0, second=0, microsecond=0)

        is_lunch = lunch_start <= now <= lunch_end

        if not is_lunch:
            logger.info("Еще не обед")
            return

        logger.info(f"Урааа, обееед! Начинаю рассылку")

        users = await get_all_active_users(session)
        success_count = 0
        block_count = 0
        fail_count = 0

        text_message = "Пора на обед!"

        for user in users:
            try:

                await bot.send_message(
                    chat_id=user.user_id,
                    text=text_message,
                    # reply_markup=keyboard,
                )

                success_count += 1

            except TelegramForbiddenError as e:
                logger.exception(f"Пользватель заблокировал бота. {e}")
                block_count += 1
                await deactivate_user(session, user.user_id)

            except Exception as e:
                fail_count += 1
                logger.exception(f"Ошибка отправки пользователю {user.user_id}: {e}")

        logger.info(
            f"Рассылка завершена.\n"
            f"Успешно: {success_count}\n"
            f"Заблокировано: {block_count}\n"
            f"Ошибок: {fail_count}"
        )

        # Отправляем отчет администраторам
        report_text = (
            f"Отчет о рассылке\n\n"
            f"Успешно: {success_count}\n"
            f"Заблокировано: {block_count}\n"
            f"Ошибок: {fail_count}"
        )

        for admin_id in constants.ADMIN_IDS_TELEGRAM:
            try:
                await bot.send_message(chat_id=admin_id, text=report_text)
            except Exception as e:
                logger.exception(f"Не удалось отправить отчет админу {admin_id}: {e}")


def setup_scheduler(bot) -> AsyncIOScheduler:
    """Настройка планировщика задач"""
    scheduler = AsyncIOScheduler(timezone=pytz.timezone(constants.TIMEZONE))

    # Проверяем рассылки каждую минуту
    scheduler.add_job(
        check_lunch,
        trigger=IntervalTrigger(seconds=constants.SCHEDULER_CHECK_INTERVAL_SECOND),
        args=[bot],
        id="check_lunch",
        name="Проверка обеденного времени",
        replace_existing=True
    )

    logger.info(
        f"Планировщик настроен. Проверка каждые {constants.SCHEDULER_CHECK_INTERVAL_SECOND} секунд"
    )

    return scheduler