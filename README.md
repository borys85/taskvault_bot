# TaskVault Bot 🤖

Telegram-бот для управления задачами с использованием Python, aiogram и SQLite3.

## 📋 Описание

TaskVault Bot позволяет пользователям создавать, просматривать и экспортировать свои задачи прямо в Telegram. Все данные сохраняются в локальной базе данных SQLite и доступны между перезапусками бота.

## 🚀 Установка и запуск

### Требования

- Python 3.8 или выше
- Telegram Bot Token (получить у [@BotFather](https://t.me/BotFather))

### Шаг 1: Клонирование/создание проекта

```bash
cd taskvault_bot
```

### Шаг 2: Установка зависимостей

**Важно:** Используйте команду `pip install -r requirements.txt`, а не просто `install`.

**Windows (PowerShell):**

```powershell
pip install -r requirements.txt
```

**Linux/Mac:**

```bash
pip install -r requirements.txt
```

Если команда `pip` не найдена, попробуйте:

- `python -m pip install -r requirements.txt`
- или `python3 -m pip install -r requirements.txt`

### Шаг 3: Настройка токена бота

Откройте файл `bot.py` и замените `YOUR_BOT_TOKEN_HERE` на ваш токен от @BotFather:

```python
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
```

**Или** установите переменную окружения:

**Windows (PowerShell):**

```powershell
$env:BOT_TOKEN="ваш_токен_здесь"
```

**Linux/Mac:**

```bash
export BOT_TOKEN="ваш_токен_здесь"
```

### Шаг 4: Запуск бота

```bash
python main.py
```

После запуска вы увидите сообщение:

```
База данных инициализирована: data/tasks.db
Бот запущен...
База данных: data/tasks.db
```

## 📝 Команды бота

| Команда     | Описание                              |
| ----------- | ------------------------------------- |
| `/start`    | Приветствие и список доступных команд |
| `/add`      | Добавить новую задачу                 |
| `/list`     | Показать все ваши задачи              |
| `/list_csv` | Выгрузить задачи в CSV файл           |

## 💬 Примеры диалогов

### Команда /start

```
Пользователь: /start

Бот: 👋 Привет! Я TaskVault Bot — бот для управления задачами.

📋 Доступные команды:
/add - Добавить новую задачу
/list - Показать все задачи
/list_csv - Выгрузить задачи в CSV файл

Начните работу с добавления задачи командой /add
```

### Команда /add

```
Пользователь: /add

Бот: 📝 Введите текст задачи:

Пользователь: Купить молоко

Бот: ✅ Задача добавлена!
     ID: 1
     Задача: Купить молоко
```

### Команда /list

```
Пользователь: /list

Бот: 📋 Ваши задачи:

     🔹 ID: 2
        Задача: Записаться к врачу
        Дата: 2025-11-08 19:30:15

     🔹 ID: 1
        Задача: Купить молоко
        Дата: 2025-11-08 19:25:10
```

### Команда /list_csv

```
Пользователь: /list_csv

Бот: [Отправляет файл tasks.csv]

     📊 Ваши задачи в CSV формате
```

CSV файл открывается в Excel/LibreOffice и содержит:

| ID  | Задача             | Дата создания       |
| --- | ------------------ | ------------------- |
| 2   | Записаться к врачу | 2025-11-08 19:30:15 |
| 1   | Купить молоко      | 2025-11-08 19:25:10 |

## 🗄️ Структура базы данных

База данных SQLite создается автоматически в папке `data/tasks.db`.

### Таблица `tasks`

| Поле         | Тип     | Описание                                      |
| ------------ | ------- | --------------------------------------------- |
| `id`         | INTEGER | Уникальный идентификатор задачи (PRIMARY KEY) |
| `text`       | TEXT    | Текст задачи                                  |
| `user`       | INTEGER | ID пользователя Telegram                      |
| `created_at` | TEXT    | Дата и время создания задачи                  |

## 📁 Структура проекта

```
taskvault_bot/
├── main.py              # Основной файл с логикой бота
├── requirements.txt    # Зависимости проекта
├── README.md          # Документация
└── database/              # Папка для данных
    ├── tasks.db       # База данных SQLite (создается автоматически)
    └── tasks.csv      # CSV файл с задачами (создается при экспорте)
```

## 🔧 Технические детали

- **Фреймворк**: aiogram 3.13.1
- **База данных**: SQLite3
- **Кодировка CSV**: UTF-8 BOM (для корректного отображения в Excel)
- **Разделитель CSV**: точка с запятой (;)

## 🎯 Расширение функционала

Вот несколько идей для улучшения бота:

### 1. Удаление всех задач

Команда `/clear` для удаления всех задач пользователя:

```python
@dp.message(Command("clear"))
async def cmd_clear(message: Message):
    user_id = message.from_user.id
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE user = ?", (user_id,))
    conn.commit()
    conn.close()
    await message.answer("✅ Все задачи удалены!")
```

### 2. Редактирование задачи

Команда `/edit <id>` для изменения текста задачи:

```python
@dp.message(Command("edit"))
async def cmd_edit(message: Message, state: FSMContext):
    # Парсинг ID из команды
    # Запрос нового текста
    # Обновление в БД
    pass
```

### 3. Удаление задачи

Команда `/delete <id>` для удаления конкретной задачи:

```python
@dp.message(Command("delete"))
async def cmd_delete(message: Message):
    # Парсинг ID из команды
    # Удаление задачи из БД
    await message.answer(f"✅ Задача {task_id} удалена!")
```

### 4. Inline-кнопки для управления задачами

Добавить кнопки "Удалить", "Изменить", "Выполнено" прямо под каждой задачей:

```python
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Выполнено", callback_data=f"done_{task_id}")],
    [InlineKeyboardButton(text="✏️ Изменить", callback_data=f"edit_{task_id}")],
    [InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete_{task_id}")]
])
```

### 5. Docker-контейнер для деплоя

Создать `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot.py .

CMD ["python", "bot.py"]
```

И `docker-compose.yml`:

```yaml
version: "3.8"

services:
  bot:
    build: .
    environment:
      - BOT_TOKEN=${BOT_TOKEN}
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

### 6. Поддержка статуса и категории задач

Расширить таблицу `tasks` дополнительными полями:

```sql
ALTER TABLE tasks ADD COLUMN status TEXT DEFAULT 'новая';
ALTER TABLE tasks ADD COLUMN category TEXT DEFAULT 'общая';
```

Добавить команды для изменения статуса:

- `/done <id>` - отметить задачу как выполненную
- `/category <id> <категория>` - установить категорию задачи

### 7. Дополнительные функции

- **Напоминания**: уведомления о задачах в определенное время
- **Приоритеты**: высокий/средний/низкий приоритет задач
- **Поиск**: команда `/search <текст>` для поиска задач
- **Статистика**: команда `/stats` для отображения статистики по задачам
- **Экспорт в другие форматы**: JSON, TXT, Markdown

## 📄 Лицензия

Этот проект создан в образовательных целях.

## 🤝 Вклад

Предложения по улучшению и pull request'ы приветствуются!

## 📞 Поддержка

Если у вас возникли вопросы или проблемы, создайте issue в репозитории проекта.

---

**Приятного использования TaskVault Bot! 🚀**
# taskvault_bot
