"""
Обработчики команд Telegram-бота.
Здесь описана логика всех команд: /start, /add, /list, /list_csv
"""

from aiogram import Router, types, F
from aiogram.filters import Command, CommandStart
from aiogram.types import BufferedInputFile
from aiogram.fsm.context import FSMContext

from database import add_task, get_all_tasks, get_tasks_csv, get_task_by_id, update_task_status
from keyboards import (
    get_main_keyboard, get_category_keyboard, get_status_keyboard,
    get_tasks_keyboard, get_edit_status_keyboard,
    CATEGORIES, STATUSES
)
from handlers.states import TaskStates

# Создаём роутер — это "контейнер" для обработчиков
router = Router()


@router.message(CommandStart())
async def cmd_start(message: types.Message):
    """
    Обработчик команды /start.
    Приветствует пользователя и показывает основную клавиатуру.
    """
    user_name = message.from_user.first_name or "Пользователь"
    
    welcome_text = (
        f"👋 Привет, {user_name}!\n\n"
        "Я бот для командной работы с задачами.\n\n"
        "📝 Доступные команды:\n"
        "/add — добавить задачу\n"
        "/list — показать все задачи\n"
        "/list_csv — скачать задачи в CSV\n"
    )
    
    await message.answer(welcome_text, reply_markup=get_main_keyboard())


@router.message(Command("add"))
async def cmd_add(message: types.Message, state: FSMContext):
    """
    Обработчик команды /add.
    Начинает процесс добавления задачи.
    """
    await state.set_state(TaskStates.waiting_for_task_text)
    await message.answer(
        "📝 Введите текст задачи:\n"
        "(или /cancel для отмены)"
    )


@router.message(Command("list"))
async def cmd_list(message: types.Message):
    """
    Обработчик команды /list.
    Выводит список всех задач из базы данных.
    """
    tasks = await get_all_tasks()
    
    if not tasks:
        await message.answer("📭 Список задач пуст.")
        return
    
    lines = ["📋 <b>Список задач:</b>\n"]
    
    for task_id, text, user, category, status, created_at in tasks:
        cat_name = CATEGORIES.get(category, category)
        status_name = STATUSES.get(status, status)
        
        lines.append(f"<b>#{task_id}</b> {text}")
        lines.append(f"   {cat_name} | {status_name}")
        lines.append(f"   👤 {user} | 🕐 {created_at}\n")
    
    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("list_csv"))
async def cmd_list_csv(message: types.Message):
    """
    Обработчик команды /list_csv.
    Отправляет файл CSV со всеми задачами.
    """
    tasks = await get_all_tasks()
    
    if not tasks:
        await message.answer("📭 Список задач пуст. Нечего экспортировать.")
        return
    
    csv_content = await get_tasks_csv()
    csv_bytes = ('\ufeff' + csv_content).encode('utf-8')
    
    document = BufferedInputFile(
        file=csv_bytes,
        filename="tasks.csv"
    )
    
    await message.answer_document(
        document=document,
        caption="📊 Список задач в формате CSV"
    )


# --- Обработчики кнопок клавиатуры ---

@router.message(F.text == "📋 Список задач")
async def btn_list(message: types.Message):
    await cmd_list(message)


@router.message(F.text == "📊 Скачать CSV")
async def btn_csv(message: types.Message):
    await cmd_list_csv(message)


@router.message(F.text == "➕ Добавить задачу")
async def btn_add_task(message: types.Message, state: FSMContext):
    """
    Обработчик кнопки "Добавить задачу".
    """
    await state.set_state(TaskStates.waiting_for_task_text)
    await message.answer(
        "📝 Введите текст задачи:\n"
        "(или /cancel для отмены)"
    )


@router.message(F.text == "✏️ Изменить статус")
async def btn_edit_status(message: types.Message, state: FSMContext):
    """
    Обработчик кнопки "Изменить статус".
    Показывает список задач для выбора.
    """
    tasks = await get_all_tasks()
    
    if not tasks:
        await message.answer("📭 Список задач пуст. Нечего редактировать.")
        return
    
    await state.set_state(TaskStates.editing_task_status)
    await message.answer(
        "✏️ Выберите задачу для изменения статуса:",
        reply_markup=get_tasks_keyboard(tasks)
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    """
    Отмена текущего действия и сброс состояния.
    """
    await state.clear()
    await message.answer("❌ Действие отменено.", reply_markup=get_main_keyboard())


# --- FSM: Добавление задачи (текст -> категория -> статус) ---

@router.message(TaskStates.waiting_for_task_text)
async def process_task_text(message: types.Message, state: FSMContext):
    """
    Шаг 1: Получаем текст задачи, запрашиваем категорию.
    """
    task_text = message.text.strip()
    
    if not task_text:
        await message.answer("❌ Текст задачи не может быть пустым. Попробуйте ещё раз:")
        return
    
    user = message.from_user.username or message.from_user.first_name
    await state.update_data(task_text=task_text, user=user)
    
    await state.set_state(TaskStates.waiting_for_category)
    await message.answer(
        "📂 Выберите категорию:",
        reply_markup=get_category_keyboard()
    )


@router.callback_query(TaskStates.waiting_for_category, F.data.startswith("category:"))
async def process_category(callback: types.CallbackQuery, state: FSMContext):
    """
    Шаг 2: Получаем категорию, запрашиваем статус.
    """
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    
    await state.set_state(TaskStates.waiting_for_status)
    await callback.answer()
    
    await callback.message.edit_text(
        f"📂 Категория: {CATEGORIES[category]}\n\n"
        "📊 Выберите статус:",
        reply_markup=get_status_keyboard()
    )


@router.callback_query(TaskStates.waiting_for_status, F.data.startswith("status:"))
async def process_status(callback: types.CallbackQuery, state: FSMContext):
    """
    Шаг 3: Получаем статус, сохраняем задачу в БД.
    """
    status = callback.data.split(":")[1]
    
    data = await state.get_data()
    task_text = data["task_text"]
    user = data["user"]
    category = data["category"]
    
    task_id = await add_task(task_text, user, category, status)
    
    await state.clear()
    await callback.answer("✅ Задача добавлена!")
    
    await callback.message.edit_text(
        f"✅ Задача #{task_id} добавлена!\n\n"
        f"📝 {task_text}\n"
        f"📂 {CATEGORIES[category]}\n"
        f"📊 {STATUSES[status]}"
    )


# --- FSM: Редактирование статуса задачи ---

@router.callback_query(F.data == "cancel_edit")
async def cancel_edit(callback: types.CallbackQuery, state: FSMContext):
    """
    Отмена редактирования.
    """
    await state.clear()
    await callback.answer("Отменено")
    await callback.message.edit_text("❌ Редактирование отменено.")


@router.callback_query(TaskStates.editing_task_status, F.data.startswith("edit_task:"))
async def select_task_to_edit(callback: types.CallbackQuery, state: FSMContext):
    """
    Выбрана задача для редактирования — показываем выбор нового статуса.
    """
    task_id = int(callback.data.split(":")[1])
    
    # Получаем информацию о задаче
    task = await get_task_by_id(task_id)
    if not task:
        await callback.answer("❌ Задача не найдена")
        await state.clear()
        return
    
    task_id, text, user, category, status, created_at = task
    
    await callback.answer()
    await callback.message.edit_text(
        f"✏️ Редактирование задачи #{task_id}\n\n"
        f"📝 {text}\n"
        f"📂 {CATEGORIES.get(category, category)}\n"
        f"📊 Текущий статус: {STATUSES.get(status, status)}\n\n"
        "Выберите новый статус:",
        reply_markup=get_edit_status_keyboard(task_id)
    )


@router.callback_query(F.data.startswith("new_status:"))
async def apply_new_status(callback: types.CallbackQuery, state: FSMContext):
    """
    Применяем новый статус к задаче.
    """
    # Формат: new_status:{task_id}:{status}
    parts = callback.data.split(":")
    task_id = int(parts[1])
    new_status = parts[2]
    
    # Обновляем статус в БД
    success = await update_task_status(task_id, new_status)
    
    await state.clear()
    
    if success:
        await callback.answer("✅ Статус обновлён!")
        await callback.message.edit_text(
            f"✅ Статус задачи #{task_id} изменён на:\n"
            f"📊 {STATUSES[new_status]}"
        )
    else:
        await callback.answer("❌ Ошибка")
        await callback.message.edit_text("❌ Не удалось обновить статус.")

