"""
Inline-клавиатуры для бота.
Inline-кнопки появляются прямо под сообщением (не прячутся как Reply).
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_category_keyboard() -> InlineKeyboardMarkup:
    """
    Клавиатура для выбора категории задачи.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💼 Работа", callback_data="category:work"),
                InlineKeyboardButton(text="🏠 Личное", callback_data="category:personal"),
            ],
        ]
    )
    return keyboard


def get_status_keyboard() -> InlineKeyboardMarkup:
    """
    Клавиатура для выбора статуса задачи.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🆕 Новая", callback_data="status:new"),
            ],
            [
                InlineKeyboardButton(text="🔄 В работе", callback_data="status:in_progress"),
            ],
            [
                InlineKeyboardButton(text="✅ Выполнена", callback_data="status:done"),
            ],
        ]
    )
    return keyboard


# Словари для преобразования callback_data в читаемый текст
CATEGORIES = {
    "work": "💼 Работа",
    "personal": "🏠 Личное",
}

STATUSES = {
    "new": "🆕 Новая",
    "in_progress": "🔄 В работе",
    "done": "✅ Выполнена",
}
