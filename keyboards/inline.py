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


def get_tasks_keyboard(tasks: list) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру со списком задач для выбора.
    
    Аргументы:
        tasks: список задач (id, text, user, category, status, created_at)
    """
    buttons = []
    for task in tasks:
        task_id, text, user, category, status, created_at = task
        # Обрезаем текст если слишком длинный
        short_text = text[:30] + "..." if len(text) > 30 else text
        status_icon = STATUSES.get(status, "").split()[0] if status in STATUSES else ""
        
        buttons.append([
            InlineKeyboardButton(
                text=f"{status_icon} #{task_id} {short_text}",
                callback_data=f"edit_task:{task_id}"
            )
        ])
    
    # Добавляем кнопку отмены
    buttons.append([
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_edit")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_edit_status_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """
    Клавиатура для выбора нового статуса при редактировании.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🆕 Новая", callback_data=f"new_status:{task_id}:new"),
            ],
            [
                InlineKeyboardButton(text="🔄 В работе", callback_data=f"new_status:{task_id}:in_progress"),
            ],
            [
                InlineKeyboardButton(text="✅ Выполнена", callback_data=f"new_status:{task_id}:done"),
            ],
            [
                InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_edit"),
            ],
        ]
    )
    return keyboard
