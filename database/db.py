"""
Модуль для работы с базой данных SQLite.
Содержит все функции для CRUD-операций с задачами.
"""

import aiosqlite
import csv
import io
from datetime import datetime
from config import DB_PATH


async def init_db():
    """
    Инициализация базы данных.
    Создаёт таблицу tasks, если она ещё не существует.
    
    Структура таблицы:
    - id: уникальный идентификатор задачи (автоинкремент)
    - text: текст задачи
    - user: имя пользователя, создавшего задачу
    - category: категория (work/personal)
    - status: статус (new/in_progress/done)
    - created_at: дата и время создания
    """
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                category TEXT DEFAULT 'work',
                status TEXT DEFAULT 'new',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def add_task(text: str, user: str, category: str, status: str) -> int:
    """
    Добавляет новую задачу в базу данных.
    
    Аргументы:
        text: текст задачи
        user: имя пользователя (username или first_name)
        category: категория (work/personal)
        status: статус (new/in_progress/done)
    
    Возвращает:
        id созданной задачи
    """
    async with aiosqlite.connect(DB_PATH) as db:
        # Получаем текущее локальное время
        local_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor = await db.execute(
            "INSERT INTO tasks (text, user, category, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (text, user, category, status, local_time)
        )
        await db.commit()
        return cursor.lastrowid


async def get_all_tasks() -> list:
    """
    Получает все задачи из базы данных.
    
    Возвращает:
        Список кортежей (id, text, user, category, status, created_at)
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, text, user, category, status, created_at FROM tasks ORDER BY created_at DESC"
        )
        tasks = await cursor.fetchall()
        return tasks


async def get_tasks_csv() -> str:
    """
    Генерирует CSV-строку со всеми задачами.
    """
    tasks = await get_all_tasks()
    
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    
    # Заголовки с новыми колонками
    writer.writerow(['ID', 'Задача', 'Автор', 'Категория', 'Статус', 'Дата создания'])
    
    for task in tasks:
        writer.writerow(task)
    
    return output.getvalue()

