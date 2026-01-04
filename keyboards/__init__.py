"""
Пакет клавиатур бота.
Содержит Reply и Inline клавиатуры.
"""

from .reply import get_main_keyboard
from .inline import (
    get_category_keyboard, get_status_keyboard, 
    get_tasks_keyboard, get_edit_status_keyboard,
    CATEGORIES, STATUSES
)
