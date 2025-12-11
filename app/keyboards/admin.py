from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu_admin_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Статистика")],
            [KeyboardButton(text="Экспорт пользователей в CSV")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

