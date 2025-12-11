import csv
from datetime import datetime
from io import StringIO

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.cruds.users import get_user, create_user, get_stats, export_users
from app.keyboards.admin import main_menu_admin_keyboard
from app.keyboards.users import get_phone_keyboard
from constants import constants

router = Router()


@router.message(CommandStart())
@router.message(Command("restart"))
async def cmd_restart(message: Message, session: AsyncSession):
    user = await get_user(session, message.from_user.id)

    if user:
        if message.from_user.id in constants.ADMIN_IDS_TELEGRAM:
            await message.answer(
                "Здравствуй, босс!",
                reply_markup=main_menu_admin_keyboard()
            )
            return
        else:
            await message.answer(
                "Вы уже зарегистрированы",
                reply_markup=ReplyKeyboardRemove()
            )
            return

    welcome_text = (
        "Добро пожаловать!"
    )

    await message.answer(welcome_text, reply_markup=get_phone_keyboard())


@router.message(Command("cancel"))
@router.message(F.text == "Отмена")
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()

    if message.from_user.id in constants.ADMIN_IDS_TELEGRAM:
        await message.answer(
            "Действие отменено.",
            reply_markup=main_menu_admin_keyboard()
        )
    else:
        await message.answer("Действие отменено.")


@router.message(F.contact)
async def process_contact(message: Message, session: AsyncSession):
    if message.contact.user_id != message.from_user.id:
        await message.answer("Пожалуйста, отправьте свой собственный номер телефона.")
        return

    user = await get_user(session, message.from_user.id)

    if user:
        if message.from_user.id in constants.ADMIN_IDS_TELEGRAM:
            await message.answer(
                "Здравствуй, босс!",
                reply_markup=main_menu_admin_keyboard()
            )
            return
        else:
            await message.answer(
                "Вы уже зарегистрированы!",
                reply_markup=ReplyKeyboardRemove()
            )
            return

    await create_user(
        session,
        user_id=message.from_user.id,
        phone_number=message.contact.phone_number,
        first_name=message.from_user.first_name,
        username=message.from_user.username
    )

    if message.from_user.id in constants.ADMIN_IDS_TELEGRAM:
        await message.answer(
            "Здравствуй, босс!",
            reply_markup=main_menu_admin_keyboard()
        )
        return
    else:
        success_text = (
            "Спасибо! Вы успешно зарегистрировались!"
        )

        await message.answer(success_text, reply_markup=ReplyKeyboardRemove())


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if message.from_user.id not in constants.ADMIN_IDS_TELEGRAM:
        return

    admin_text = (
        "🔧 Админ-панель\n\n"
        "Доступные команды:\n"
        "/stats - Статистика пользователей\n"
        "/export - Экспорт базы данных в CSV"
    )

    await message.answer(admin_text, reply_markup=main_menu_admin_keyboard())


@router.message(Command("stats"))
@router.message(F.text == 'Статистика')
async def cmd_stats(message: Message, session: AsyncSession):
    if message.from_user.id not in constants.ADMIN_IDS_TELEGRAM:
        return

    stats = await get_stats(session)

    stats_text = (
        f"Статистика\n\n"
        f"Всего пользователей: {stats['total']}\n"
        f"Новых за сегодня: {stats['new_today']}"
    )

    await message.answer(stats_text, reply_markup=main_menu_admin_keyboard())


@router.message(Command("export"))
@router.message(F.text == 'Экспорт пользователей в CSV')
async def cmd_export(message: Message, session: AsyncSession):
    if message.from_user.id not in constants.ADMIN_IDS_TELEGRAM:
        return

    users_data = await export_users(session)

    output = StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["user_id", "phone_number", "first_name", "username", "is_active", "registered_at"]
    )
    writer.writeheader()
    writer.writerows(users_data)

    csv_content = output.getvalue()
    output.close()

    from aiogram.types import BufferedInputFile

    file = BufferedInputFile(
        csv_content.encode('utf-8'),
        filename=f"users_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    )

    await message.answer_document(
        document=file,
        caption=f"Экспорт пользователей\nВсего: {len(users_data)}",
        reply_markup=main_menu_admin_keyboard()
    )


# @router.message(Command("scheduled"))
# @router.message(F.text == "Запланированные рассылки")
# async def cmd_scheduled(message: Message, session: AsyncSession):
#     if message.from_user.id not in config.ADMIN_IDS:
#         return
#
#     broadcasts = await get_all_scheduled_broadcasts(session, include_sent=False)
#
#     if not broadcasts:
#         await message.answer("Нет запланированных рассылок", reply_markup=main_menu_admin_keyboard())
#         return
#
#     tz = pytz.timezone(config.TIMEZONE)
#
#     for broadcast in broadcasts:
#         scheduled_date_local = broadcast.scheduled_date.replace(tzinfo=pytz.UTC).astimezone(tz)
#
#         text = (
#             f"{broadcast.name}\n"
#             f"ID: {broadcast.id}\n"
#             f"Дата: {scheduled_date_local.strftime('%d.%m.%Y %H:%M')} {config.TIMEZONE}\n"
#             f"Текст: {broadcast.text[:100]}{'...' if len(broadcast.text) > 100 else ''}\n"
#             f"Фото: {'Да' if broadcast.photos else 'Нет'}"
#         )
#
#         keyboard = InlineKeyboardMarkup(inline_keyboard=[
#             [
#                 InlineKeyboardButton(
#                     text="Удалить",
#                     callback_data=f"delete_broadcast_{broadcast.id}"
#                 )
#             ]
#         ])
#
#         await message.answer(text, reply_markup=keyboard)
#     await message.answer(f"Найдено: {len(broadcasts)}", reply_markup=main_menu_admin_keyboard())