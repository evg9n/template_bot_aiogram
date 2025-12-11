import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.db.database import async_session, init_db
from app.handlers import base
from app.scheduler import setup_scheduler

from constants import constants

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Глобальная переменная для планировщика
scheduler = None


async def on_startup(bot: Bot):
    global scheduler
    logger.info("Инициализация базы данных...")
    await init_db()
    logger.info("База данных готова!")

    logger.info("Настройка планировщика задач...")
    scheduler = setup_scheduler(bot)
    scheduler.start()
    logger.info("Планировщик запущен!")

    # Отправляем уведомление администраторам о запуске
    from app.keyboards.admin import main_menu_admin_keyboard
    for admin_id in constants.ADMIN_IDS_TELEGRAM:
        try:
            await bot.send_message(
                admin_id,
                "Юхуу, меня запустили!\nПо работаем? :)",
                reply_markup=main_menu_admin_keyboard()
            )
        except Exception as e:
            logger.error(f"Не удалось отправить уведомление админу {admin_id}: {e}")


async def on_shutdown():
    global scheduler
    logger.info("Остановка планировщика...")
    if scheduler:
        scheduler.shutdown()
    logger.info("Завершение работы бота...")


async def main():
    bot = Bot(
        token=constants.BOT_TOKEN_TELEGRAM,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(base.router)

    async def startup_wrapper():
        await on_startup(bot)

    dp.startup.register(startup_wrapper)
    dp.shutdown.register(on_shutdown)

    # Middleware для передачи сессии БД в хендлеры
    @dp.update.middleware()
    async def db_session_middleware(handler, event, data):
        async with async_session() as session:
            data["session"] = session
            return await handler(event, data)

    logger.info("Бот запущен!")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
