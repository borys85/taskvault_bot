"""
Telegram-бот для управления задачами (TaskVault Bot)
Использует aiogram для работы с Telegram API и SQLite3 для хранения данных.
"""

import os
import sqlite3
import csv
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import asyncio

# Токен бота (нужно указать свой токен от @BotFather)
BOT_TOKEN = os.getenv("BOT_TOKEN", "8153015412:AAEkEiaqNDKe1y53azDFN9VcEmLz09Ymo2I")

# Путь к базе данных
DB_PATH = os.path.join("data", "tasks.db")
CSV_PATH = os.path.join("data", "tasks.csv")

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class TaskStates(StatesGroup):
    """Состояния для FSM (Finite State Machine) при добавлении задачи."""
    waiting_for_task_text = State()


def init_database():
    """
    Инициализирует базу данных SQLite и создает таблицу tasks, если она не существует.
    
    Таблица содержит:
    - id: уникальный идентификатор задачи (INTEGER PRIMARY KEY)
    - text: текст задачи (TEXT)
    - user: ID пользователя Telegram (INTEGER)
    - created_at: дата и время создания (TEXT)
    """
    # Создаем директорию data, если её нет
    os.makedirs("data", exist_ok=True)
    
    # Подключаемся к базе данных
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Создаем таблицу tasks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            user INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"База данных инициализирована: {DB_PATH}")


def add_task(user_id: int, task_text: str) -> int:
    """
    Добавляет новую задачу в базу данных.
    
    Args:
        user_id: ID пользователя Telegram
        task_text: Текст задачи
    
    Returns:
        ID созданной задачи
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Получаем текущую дату и время
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Вставляем новую задачу
    cursor.execute("""
        INSERT INTO tasks (text, user, created_at)
        VALUES (?, ?, ?)
    """, (task_text, user_id, created_at))
    
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return task_id


def get_user_tasks(user_id: int) -> list:
    """
    Получает все задачи пользователя из базы данных.
    
    Args:
        user_id: ID пользователя Telegram
    
    Returns:
        Список кортежей (id, text, created_at)
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Выбираем все задачи пользователя, отсортированные по дате создания
    cursor.execute("""
        SELECT id, text, created_at
        FROM tasks
        WHERE user = ?
        ORDER BY created_at DESC
    """, (user_id,))
    
    tasks = cursor.fetchall()
    conn.close()
    
    return tasks


def export_tasks_to_csv(user_id: int) -> str:
    """
    Экспортирует задачи пользователя в CSV файл с кодировкой UTF-8 BOM для Excel.
    
    Args:
        user_id: ID пользователя Telegram
    
    Returns:
        Путь к созданному CSV файлу
    """
    tasks = get_user_tasks(user_id)
    
    # Создаем CSV файл с кодировкой UTF-8 BOM (для корректного отображения в Excel)
    with open(CSV_PATH, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.writer(csvfile, delimiter=';')
        
        # Записываем заголовки
        writer.writerow(['ID', 'Задача', 'Дата создания'])
        
        # Записываем задачи
        for task_id, task_text, created_at in tasks:
            writer.writerow([task_id, task_text, created_at])
    
    return CSV_PATH


@dp.message(Command("start"))
async def cmd_start(message: Message):
    """
    Обработчик команды /start.
    Приветствует пользователя и показывает список доступных команд.
    """
    welcome_text = (
        "👋 Привет! Я TaskVault Bot — бот для управления задачами.\n\n"
        "📋 Доступные команды:\n"
        "/add - Добавить новую задачу\n"
        "/list - Показать все задачи\n"
        "/list_csv - Выгрузить задачи в CSV файл\n\n"
        "Начните работу с добавления задачи командой /add"
    )
    await message.answer(welcome_text)


@dp.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    """
    Обработчик команды /add.
    Запрашивает у пользователя текст задачи и переводит в состояние ожидания.
    """
    await message.answer("📝 Введите текст задачи:")
    await state.set_state(TaskStates.waiting_for_task_text)


@dp.message(TaskStates.waiting_for_task_text)
async def process_task_text(message: Message, state: FSMContext):
    """
    Обработчик текста задачи после команды /add.
    Сохраняет задачу в базу данных и подтверждает пользователю.
    """
    task_text = message.text.strip()
    
    if not task_text:
        await message.answer("❌ Текст задачи не может быть пустым. Попробуйте снова.")
        return
    
    # Добавляем задачу в базу данных
    task_id = add_task(message.from_user.id, task_text)
    
    await message.answer(
        f"✅ Задача добавлена!\n"
        f"ID: {task_id}\n"
        f"Задача: {task_text}"
    )
    
    # Сбрасываем состояние
    await state.clear()


@dp.message(Command("list"))
async def cmd_list(message: Message):
    """
    Обработчик команды /list.
    Показывает все задачи пользователя в виде списка.
    """
    user_id = message.from_user.id
    tasks = get_user_tasks(user_id)
    
    if not tasks:
        await message.answer("📭 У вас пока нет задач. Добавьте задачу командой /add")
        return
    
    # Формируем текст со списком задач
    task_list = "📋 Ваши задачи:\n\n"
    for task_id, task_text, created_at in tasks:
        task_list += f"🔹 ID: {task_id}\n"
        task_list += f"   Задача: {task_text}\n"
        task_list += f"   Дата: {created_at}\n\n"
    
    # Telegram имеет ограничение на длину сообщения (4096 символов)
    if len(task_list) > 4096:
        # Если список слишком длинный, отправляем частями
        chunks = [task_list[i:i+4096] for i in range(0, len(task_list), 4096)]
        for chunk in chunks:
            await message.answer(chunk)
    else:
        await message.answer(task_list)


@dp.message(Command("list_csv"))
async def cmd_list_csv(message: Message):
    """
    Обработчик команды /list_csv.
    Экспортирует задачи пользователя в CSV файл и отправляет его.
    """
    user_id = message.from_user.id
    tasks = get_user_tasks(user_id)
    
    if not tasks:
        await message.answer("📭 У вас пока нет задач. Добавьте задачу командой /add")
        return
    
    try:
        # Экспортируем задачи в CSV
        csv_path = export_tasks_to_csv(user_id)
        
        # Отправляем файл пользователю
        file = FSInputFile(csv_path)
        await message.answer_document(
            file,
            caption="📊 Ваши задачи в CSV формате"
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка при создании CSV файла: {str(e)}")


async def main():
    """
    Главная функция для запуска бота.
    Инициализирует базу данных и запускает polling.
    """
    # Инициализируем базу данных
    init_database()
    
    print("Бот запущен...")
    print(f"База данных: {DB_PATH}")
    
    # Запускаем polling (опрос сервера Telegram на наличие новых сообщений)
    await dp.start_polling(bot)


if __name__ == "__main__":
    # Проверяем наличие токена
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ Ошибка: Укажите BOT_TOKEN в переменных окружения или в коде!")
        print("Получите токен у @BotFather в Telegram")
        exit(1)
    
    # Запускаем бота
    asyncio.run(main())

