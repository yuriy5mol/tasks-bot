"""
Пакет для работы с базой данных.
Содержит функции для инициализации БД и работы с задачами.
"""

from .db import init_db, add_task, get_all_tasks, get_tasks_csv, get_task_by_id, update_task_status
