"""
Состояния FSM (Finite State Machine) для бота.
FSM позволяет боту "помнить", в каком режиме находится пользователь.
"""

from aiogram.fsm.state import State, StatesGroup


class TaskStates(StatesGroup):
    """
    Группа состояний для работы с задачами.
    
    Добавление задачи:
    1. waiting_for_task_text — ввод текста задачи
    2. waiting_for_category — выбор категории
    3. waiting_for_status — выбор статуса
    
    Редактирование статуса:
    - editing_task_status — выбор нового статуса для задачи
    """
    waiting_for_task_text = State()
    waiting_for_category = State()
    waiting_for_status = State()
    editing_task_status = State()
