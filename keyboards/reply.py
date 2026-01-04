"""
Reply-клавиатуры для бота.
Reply-клавиатура — это кнопки, которые появляются под полем ввода сообщения.
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """
    Создаёт основную клавиатуру с командами.
    
    Возвращает:
        ReplyKeyboardMarkup с кнопками команд
    """
    # Создаём кнопки
    # Каждая кнопка при нажатии отправляет свой текст как сообщение
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            # Первый ряд — добавление задачи
            [
                KeyboardButton(text="➕ Добавить задачу"),
                KeyboardButton(text="✏️ Изменить статус"),
            ],
            # Второй ряд — просмотр задач
            [
                KeyboardButton(text="📋 Список задач"),
                KeyboardButton(text="📊 Скачать CSV"),
            ],
        ],
        # resize_keyboard=True делает кнопки компактнее
        resize_keyboard=True,
        # is_persistent=True — клавиатура всегда видна
        is_persistent=True,
        # input_field_placeholder — подсказка в поле ввода
        input_field_placeholder="Введите /add <задача> для добавления"
    )
    
    return keyboard
