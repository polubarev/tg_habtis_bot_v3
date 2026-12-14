from src.models.habit import HabitFieldConfig, HabitSchema

DEFAULT_REFLECTION_QUESTIONS_RU = [
    {"id": "gratitude", "text": "За что ты благодарен сегодня?"},
    {"id": "focus", "text": "Что было главным фокусом дня?"},
]

DEFAULT_REFLECTION_QUESTIONS_EN = [
    {"id": "gratitude", "text": "What are you grateful for today?"},
    {"id": "focus", "text": "What was your main focus today?"},
]

# Default habit schema for new users
DEFAULT_HABIT_SCHEMA = HabitSchema(
    fields={
        "diary": HabitFieldConfig(
            type="string",
            description="Full detailed diary in the author’s language and voice. Integrate additions without summarizing; omit bot commands. Original input is preserved separately.",
            required=False,
        ),
    },  # base fields (timestamp, date, raw_record) are always present
    version=1,
)

# Sheet column order
HABITS_SHEET_COLUMNS = [
    "timestamp",
    "date",
    "raw_record",
    "diary",
    "entry_id",
]

DREAMS_SHEET_COLUMNS = [
    "timestamp",
    "record",
    "entry_id",
]

THOUGHTS_SHEET_COLUMNS = [
    "timestamp",
    "record",
    "entry_id",
]

# Button labels
BUTTONS_RU = {
    "records": "📓 Записи",
    "review": "📊 Обзор",
    "tools": "🧰 Инструменты",
    "habits": "📝 Привычки / День",
    "dream": "😴 Сон",
    "thought": "💭 Мысль",
    "reflect": "🤔 Рефлексия",
    "week_analysis": "📊 Анализ недели",
    "on_this_day": "🕰 В этот день",
    "transcription": "🎙 Расшифровка",
    "transcription_finish": "✅ Расшифровать",
    "transcription_clear": "🗑 Очистить",
    "config": "⚙️ Настройки",
    "help": "ℹ️ Помощь",
    "cancel": "❌ Отмена",
    "back": "⬅️ Назад",
    "sheet_config": "📊 Таблица",
    "habits_config": "📋 Поля привычек",
    "reflect_config": "❓ Вопросы",
    "timezone": "🌍 Часовой пояс",
    "language": "🌐 Язык",
    "reminders": "🔔 Напоминания",
    "feedback": "💬 Обратная связь",
    "reset": "🧹 Сбросить всё",
    "admin_stats": "📊 Статистика",
    "admin_today": "Сегодня",
    "admin_week": "Неделя",
    "admin_month": "Месяц",
    "admin_last_30": "30 дней",
    "admin_users": "Пользователи",
    "admin_feedback": "💬 Отзывы",
    "admin_broadcast": "📣 Рассылка",
}

BUTTONS_EN = {
    "records": "📓 Records",
    "review": "📊 Review",
    "tools": "🧰 Tools",
    "habits": "📝 Habits / Day",
    "dream": "😴 Dream",
    "thought": "💭 Thought",
    "reflect": "🤔 Reflection",
    "week_analysis": "📊 Week Analysis",
    "on_this_day": "🕰 On this day",
    "transcription": "🎙 Transcription",
    "transcription_finish": "✅ Transcribe",
    "transcription_clear": "🗑 Clear",
    "config": "⚙️ Config",
    "help": "ℹ️ Help",
    "cancel": "❌ Cancel",
    "back": "⬅️ Back",
    "sheet_config": "📊 Sheet",
    "habits_config": "📋 Habit Fields",
    "reflect_config": "❓ Questions",
    "timezone": "🌍 Timezone",
    "language": "🌐 Language",
    "reminders": "🔔 Reminders",
    "feedback": "💬 Feedback",
    "reset": "🧹 Reset",
    "admin_stats": "📊 Stats",
    "admin_today": "Today",
    "admin_week": "Week",
    "admin_month": "Month",
    "admin_last_30": "30 days",
    "admin_users": "Users",
    "admin_feedback": "💬 Feedback",
    "admin_broadcast": "📣 Broadcast",
}

INLINE_BUTTONS_RU = {
    "today": "Сегодня",
    "yesterday": "Вчера",
    "custom_date": "Другая дата",
    "cancel": "Отмена",
    "confirm_yes": "✅ Да",
    "confirm_no": "✖ Нет",
    "existing_append": "Дополнить",
    "existing_rewrite": "Перезаписать",
    "habit_add": "➕ Добавить",
    "habit_edit": "✏️ Изменить",
    "habit_remove": "➖ Удалить",
    "habit_json": "📦 JSON",
    "habit_reset": "↩️ Сбросить",
    "habit_cancel": "✖ Отмена",
    "habit_type_string": "string",
    "habit_type_int": "int",
    "habit_type_float": "float",
    "habit_type_bool": "bool",
    "habit_type_list": "list",
    "habit_edit_name": "Название",
    "habit_edit_description": "Описание",
    "habit_edit_type": "Тип",
    "habit_edit_mode": "Режим",
    "habit_edit_options": "Варианты",
    "habit_edit_min": "Минимум",
    "habit_edit_max": "Максимум",
    "habit_edit_default": "По умолчанию",
    "habit_list_single": "Один",
    "habit_list_multiple": "Несколько",
    "question_add": "➕ Добавить",
    "question_remove": "➖ Удалить",
    "question_reset": "↩️ Сбросить",
    "question_cancel": "✖ Отмена",
    "language_en": "English",
    "language_ru": "Русский",
    "admin_broadcast_send": "✅ Отправить",
    "admin_broadcast_cancel": "✖ Отмена",
    "entry_done": "✅ Готово",
    "entry_undo": "↩️ Убрать последнее",
    "entry_retry": "🔄 Повторить",
    "entry_edit": "✏️ Начать заново",
}

INLINE_BUTTONS_EN = {
    "today": "Today",
    "yesterday": "Yesterday",
    "custom_date": "Custom date",
    "cancel": "Cancel",
    "confirm_yes": "✅ Yes",
    "confirm_no": "✖ No",
    "existing_append": "Append",
    "existing_rewrite": "Rewrite",
    "habit_add": "➕ Add",
    "habit_edit": "✏️ Edit",
    "habit_remove": "➖ Remove",
    "habit_json": "📦 JSON",
    "habit_reset": "↩️ Reset",
    "habit_cancel": "✖ Cancel",
    "habit_type_string": "string",
    "habit_type_int": "int",
    "habit_type_float": "float",
    "habit_type_bool": "bool",
    "habit_type_list": "list",
    "habit_edit_name": "Name",
    "habit_edit_description": "Description",
    "habit_edit_type": "Type",
    "habit_edit_mode": "Mode",
    "habit_edit_options": "Options",
    "habit_edit_min": "Min",
    "habit_edit_max": "Max",
    "habit_edit_default": "Default",
    "habit_list_single": "Single",
    "habit_list_multiple": "Multiple",
    "question_add": "➕ Add",
    "question_remove": "➖ Remove",
    "question_reset": "↩️ Reset",
    "question_cancel": "✖ Cancel",
    "language_en": "English",
    "language_ru": "Русский",
    "admin_broadcast_send": "✅ Send",
    "admin_broadcast_cancel": "✖ Cancel",
    "entry_done": "✅ Done",
    "entry_undo": "↩️ Undo last",
    "entry_retry": "🔄 Retry",
    "entry_edit": "✏️ Start over",
}

# Message templates (Russian)
MESSAGES_RU = {
    "diary_integration_failed": "Не удалось автоматически обработать запись. Исходный материал сохранён в черновике; дополнение оставлено дословно отдельным абзацем. Поля могут требовать проверки. Проверьте весь текст перед сохранением или нажмите «Нет» и дополните черновик для новой обработки.",
    "transcription_prompt": (
        "🎙 Отправь или перешли до 10 голосовых сообщений, аудиофайлов или видео. "
        "Общая длительность — до 60 минут. Когда закончишь, нажми «Расшифровать»."
    ),
    "transcription_resumed": "Продолжаем сбор: добавлено {count} из {max_items}.",
    "transcription_processing": "Эта подборка уже расшифровывается. Я пришлю результат сюда.",
    "transcription_retry_ready": (
        "Подборка из {count} сообщений сохранена, но задача ещё не запущена. "
        "Нажми «Расшифровать», чтобы повторить запуск."
    ),
    "transcription_added": "✅ Добавлено {count} из {max_items} · всего {duration}.",
    "transcription_duplicate": "Это сообщение уже добавлено.",
    "transcription_too_large": "Файл слишком большой. Максимум — 20 МБ.",
    "transcription_duration_limit": "Общая длительность превысит 60 минут. Этот файл не добавлен.",
    "transcription_full": "Уже добавлено 10 сообщений.",
    "transcription_empty": "Сначала отправь хотя бы одно голосовое сообщение, аудио или видео.",
    "transcription_cleared": "Подборка очищена. Можно отправлять новые сообщения.",
    "transcription_cancelled": "Расшифровка отменена.",
    "transcription_queued": "⏳ Начинаю расшифровку {count} сообщений. Результат придёт сюда.",
    "transcription_enqueue_error": "Не удалось запустить расшифровку. Подборка сохранена — попробуй ещё раз.",
    "transcription_collecting_only": "Сейчас я собираю медиа для расшифровки. Отправь голос, аудио или видео либо нажми кнопку ниже.",
    "transcription_result_title": "🎙 Расшифровка",
    "transcription_item_failed": "Не удалось расшифровать этот файл.",
    "transcription_result_file": "Расшифровка готова и приложена текстовым файлом.",
    "welcome": (
        "Привет! Я помогу вести дневник и отслеживать привычки.\n\n"
        "Сначала подключи Google Sheet, чтобы я мог сохранять записи:\n"
        "1) Открой ⚙️ Настройки → 📊 Таблица и вставь ссылку или ID Sheet.\n"
        "2) Настрой поля привычек: ⚙️ Настройки → 📋 Поля привычек (добавь метрики, которые хочешь вести).\n"
        "3) Настрой вопросы для рефлексии: ⚙️ Настройки → ❓ Вопросы (я буду задавать их при Рефлексии).\n\n"
        "Что я умею:\n"
        "• Привычки — запись дня/привычек с датой\n"
        "• Сон — записать сон\n"
        "• Мысль — быстрая заметка\n"
        "• Рефлексия — ответить на вопросы\n"
        "• Напоминания — ежедневные напоминания (в Настройках)\n"
        "• Настройки — подключить Google Sheet и настроить поля\n\n"
        "Нажми кнопку ниже, чтобы начать."
    ),
    "sheet_reminder": "Сначала укажи Google Sheet через Настройки -> Таблица.",
    "habits_restart": "Я не помню дату. Начни заново.",
    "dream_restart": "Начни заново с кнопки Сон.",
    "thought_restart": "Начни заново с кнопки Мысль.",
    "reflect_restart": "Начни заново с кнопки Рефлексия.",
    "select_date": "За какую дату хочешь сделать запись?",
    "date_custom_prompt": "Введи дату в формате YYYY-MM-DD (или dd.mm.yyyy).",
    "date_parse_error": "Не понял дату. Используй YYYY-MM-DD или dd.mm.yyyy.",
    "habit_fields_hint": "Я буду искать такие поля:\n{fields}",
    "habit_fields_hint_empty": "Пока нет полей привычек. Просто опиши день.",
    "describe_day": "Опиши свой день для {date} текстом или голосом.",
    "habits_existing_prompt": "У тебя уже есть запись за {date}. Дополнить её или перезаписать?",
    "processing": "⏳ Обрабатываю...",
    "saving_data": "💾 Сохраняю данные...",
    "confirm_entry": "📝 Черновик\nПосмотри черновик ниже и подтверди.",
    "saved_success": "✅ Сохранено!",
    "cancelled": "✖ Отменено.",
    "habits_update_prompt": "✏️ Отправь дополнение к записи. Я добавлю его к предыдущему черновику.",
    "week_analysis_title": "📊 Анализ недели",
    "week_analysis_not_enough": "Недостаточно данных за последние 7 завершённых дней. Есть {count} дней.",
    "confirm_generic": "Проверь и подтверди:",
    "error_occurred": "⚠ Произошла ошибка. Попробуй ещё раз.",
    "session_expired": "Сессия истекла — перезапусти /start или повтори команду.",
    "sheet_not_configured": "⚠ Сначала подключи Google Sheet.",
    "sheet_detected": "🔎 Похоже, это ссылка на Google Sheet. Давай настроим её.",
    "ask_sheet": (
        "Отправь ссылку или ID Google Sheets, куда писать данные.\n"
        "Требуемый доступ: \"Общий доступ → Ограничен\" и дать редактора боту."
    ),
    "sheet_permission_error": (
        "⚠ Нет доступа на запись в таблицу. "
        "Включи \"Общий доступ → Ограничен\" и дай права редактора боту."
    ),
    "sheet_write_error": (
        "⚠ Не удалось записать в таблицу. Проверь доступ и попробуй ещё раз."
    ),
    "external_timeout_error": (
        "⚠ Сервис не ответил вовремя. Попробуй ещё раз через минуту."
    ),
    "external_response_error": (
        "⚠ Получен некорректный ответ от сервиса. Попробуй ещё раз."
    ),
    "voice_transcription_error": "⚠ Не удалось распознать голос. Отправь текст.",
    "voice_download_error": "⚠ Не удалось скачать голосовое сообщение. Попробуй ещё раз или отправь текст.",
    "voice_too_large": (
        "⚠ Голосовое сообщение слишком большое. "
        "Telegram позволяет боту скачать не более 20 МБ. Отправь более короткую запись."
    ),
    "sheet_saved": "✅ Гугл-таблица сохранена.",
    "sheet_url_invalid": "Это не похоже на ссылку или ID таблицы.",
    "sheet_already_claimed": (
        "⚠ Эта таблица уже подключена к другому аккаунту.\n"
        "Используй прежний Telegram-аккаунт, свяжись с администратором или создай новую."
    ),
    "sheet_private_chat_required": "Подключить таблицу можно только в личном чате с ботом.",
    "sheet_link_challenge": (
        "В этой таблице создай вкладку «Bot Verification» и вставь в A1 код:\n\n"
        "{code}\n\nОтправь «Проверить» здесь в течение 10 минут. "
        "После подключения код можно удалить из ячейки."
    ),
    "sheet_link_expired": "Код истёк. Отправь ссылку на таблицу ещё раз.",
    "sheet_link_proof_missing": (
        "Код не совпал. Проверь ячейку A1 на вкладке «Bot Verification» "
        "в той же таблице и отправь «Проверить» ещё раз."
    ),
    "sheet_base_url_notice": "Использую базовую ссылку: {url}",
    "config_cancelled": "Настройка отменена.",
    "language_prompt": "Выбери язык интерфейса.",
    "language_saved": "✅ Язык сохранён.",
    "empty_value": "нет",
    "dream_prompt": "Опиши свой сон текстом или голосом.",
    "dream_saved": "✅ Сон сохранён.",
    "thought_prompt": "Окей, напиши мысль или заметку (текст/голос).",
    "thought_saved": "✅ Мысль сохранена.",
    "no_reflection_questions": "Нет вопросов для размышлений. Добавь их в /config.",
    "reflect_intro": "Ответь на вопросы текстом или голосом, при необходимости несколькими сообщениями. Список вопросов:\n{questions}",
    "reflect_done": "✅ Ответы сохранены.",
    "reflect_seeded": "Добавил вопросы по умолчанию.",
    "llm_disabled": "LLM отключена — использую сырые ответы, где возможно.",
    "voice_disabled": "Голос пока недоступен (нет ключа для STT). Отправь текст.",
    "voice_transcribed": "Расшифровка голоса: {text}",
    "video_transcribed": "Расшифровка видео: {text}",
    "video_disabled": "Расшифровка видео пока недоступна. Попробуй позже.",
    "video_too_large": "Видео слишком большое для скачивания. Максимум — 20 МБ.",
    "video_download_error": "⚠ Не удалось скачать видео. Попробуй ещё раз.",
    "video_transcription_error": "⚠ Не удалось расшифровать видео. Попробуй ещё раз.",
    "entry_collect_intro": "Отправь одну или несколько частей текстом или голосом. Когда закончишь, нажми «Готово».",
    "entry_collect_status": "🧩 Собираю запись\nЧастей: {count}\nОбъём: {length} / {limit}",
    "entry_collect_too_large": "⚠ Эта часть превышает общий лимит {limit}. Предыдущие части сохранены.",
    "entry_collect_empty": "Сначала отправь хотя бы одну часть записи.",
    "entry_collect_undo_empty": "Пока нечего удалять.",
    "entry_collect_processing": "⏳ Обрабатываю собранную запись...",
    "entry_collect_failed": "⚠ Не удалось обработать запись. Текст сохранён — можно повторить, начать заново или отменить.",
    "help": (
        "🤖 *Помощь*\n\n"
        "Я умею вести дневник и трекать привычки в Google Sheet.\n\n"
        "📎 *Основные команды*:\n"
        "• 📝 *Привычки* — спрошу дату, затем можно отправить сводку дня, голосом или текстом.\n"
        "• 😴 *Сон* — запишу сон (добавлю в таблицу).\n"
        "• 💭 *Мысль* — быстрая заметка, чтобы не забыть.\n"
        "• 🤔 *Рефлексия* — задам список вопросов (настраиваются).\n"
        "• 🔔 *Напоминания* — ежедневное напоминание (Настройки → 🔔 Напоминания).\n"
        "• ⚙️ *Настройки* — подключение таблицы и редактирование полей.\n\n"
        "Главное меню: 📓 *Записи*, 📊 *Обзор*, 🧰 *Инструменты*, ⚙️ *Настройки*.\n"
        "Запись дня, сон, мысль и рефлексия находятся в разделе 📓 *Записи*.\n"
        "Анализ недели и «В этот день» — в 📊 *Обзоре*.\n"
        "Расшифровка и помощь — в 🧰 *Инструментах*.\n\n"
        "Чтобы отменить текущее действие, нажми ❌ *Отмена* или отправь /cancel."
    ),
    "habit_config_intro": (
        "Текущие поля:\n{fields}\n\n"
        "Что сделать:\n"
        "• ➕ Добавить поле (короткие шаги)\n"
        "• ✏️ Изменить поле\n"
        "• ➖ Удалить поле\n"
        "• ↩️ Сбросить к стандартным\n"
        "• 📦 Добавить несколько сразу (JSON, для опытных)\n\n"
        "Примеры полей:\n"
        "• вода — число 0–20\n"
        "• настроение — текст\n"
        "• боль — число 0–10\n"
        "• витамины — да/нет\n"
        "• кофе — число 0.0–5.0\n\n"
        "Нажми кнопку ниже."
    ),
    "habit_add_name_prompt": (
        "⭐️ *Шаг 1: Название*\n"
        "Короткая метка: только буквы/цифры, без пробелов. Пример: *вода* или *настроение*.\n"
        "Если нужно добавить много полей — нажми 📦 JSON."
    ),
    "habit_add_name_invalid": "Название не подошло. Нужны буквы/цифры без пробелов. Пример: вода.",
    "habit_add_name_taken": "Такое название уже есть. Придумай другое, например вода2.",
    "habit_add_name_reserved": "Это служебное название. Выбери другое, например вода.",
    "habit_add_description_prompt": (
        "⭐️ *Шаг 2: Описание*\n"
        "Поясни, что это за поле. Пример: «Стаканы воды»."
    ),
    "habit_add_description_error": "Нужно короткое описание. Пример: «Стаканы воды».",
    "habit_add_type_prompt": (
        "⭐️ *Шаг 3: Тип значения*\n"
        "Выбери один вариант:\n"
        "• string — текст (например, настроение)\n"
        "• int — целое число (например, 3)\n"
        "• float — число с точкой (например, 2.5)\n"
        "• bool — да/нет (например, выпил витамины)\n"
        "• list — выбор из списка (например, место работы)\n\n"
        "Нажми кнопку ниже."
    ),
    "habit_add_type_error": (
        "Не понял тип. Нажми кнопку или напиши: string, int, float, bool или list. Пример: int."
    ),
    "habit_add_list_mode_prompt": (
        "⭐️ *Шаг 4: Режим списка*\n"
        "Выбери режим: один вариант или несколько."
    ),
    "habit_add_list_options_prompt": (
        "⭐️ *Шаг 5: Варианты*\n"
        "Отправь варианты через запятую. Пример: дом, офис, отпуск."
    ),
    "habit_add_list_options_error": (
        "Нужно минимум два варианта через запятую. Пример: дом, офис."
    ),
    "habit_add_min_prompt_int": (
        "⭐️ *Шаг 4: Минимум (необязательно)*\n"
        "Введи минимальное целое число, например 0. Или '-' чтобы пропустить."
    ),
    "habit_add_min_prompt_float": (
        "⭐️ *Шаг 4: Минимум (необязательно)*\n"
        "Введи минимальное число, например 0.5. Или '-' чтобы пропустить."
    ),
    "habit_add_min_error": (
        "Не похоже на число. Введи число (например, 0 или 0.5) или '-' чтобы пропустить."
    ),
    "habit_add_max_prompt_int": (
        "⭐️ *Шаг 5: Максимум (необязательно)*\n"
        "Введи максимальное целое число, например 10. Или '-' чтобы пропустить."
    ),
    "habit_add_max_prompt_float": (
        "⭐️ *Шаг 5: Максимум (необязательно)*\n"
        "Введи максимальное число, например 10.5. Или '-' чтобы пропустить."
    ),
    "habit_add_max_error": (
        "Не похоже на число. Введи число (например, 10 или 10.5) или '-' чтобы пропустить."
    ),
    "habit_add_max_less_than_min": (
        "Максимум не может быть меньше минимума ({min}). Введи число >= {min} или '-' чтобы пропустить."
    ),
    "habit_json_prompt": (
        "Хочешь добавить несколько полей сразу? Можно отправить JSON (для опытных).\n"
        "Пример (можно копировать):\n"
        "```json\n"
        "[\n"
        "  {\n"
        '    "name": "вода",\n'
        '    "description": "Стаканы воды",\n'
        '    "type": "int",\n'
        '    "minimum": 0,\n'
        '    "maximum": 20,\n'
        '    "required": true\n'
        "  },\n"
        "  {\n"
        '    "name": "настроение",\n'
        '    "description": "Как ты себя чувствуешь",\n'
        '    "type": "string",\n'
        '    "required": true\n'
        "  }\n"
        "]\n"
        "```"
    ),
    "habit_json_error": (
        "Не получилось прочитать JSON. Проверь формат и попробуй ещё раз. "
        "Если это сложно — используй кнопку ➕ Добавить."
    ),
    "habit_json_result_added": "✅ Добавлены поля: {added}",
    "habit_json_result_skipped": "⚠️ Пропущены (уже есть или базовые): {skipped}",
    "habit_json_result_none": "Ничего не добавлено. Проверь JSON по примеру или используй ➕ Добавить.",
    "habit_remove_prompt": (
        "Текущие пользовательские поля:\n{fields}\n"
        "Нажми кнопку поля или напиши его название. Пример: вода."
    ),
    "habit_remove_error": "Не нашёл такое поле. Проверь название и попробуй ещё раз. Пример: вода.",
    "habit_edit_prompt": (
        "Выбери поле для редактирования или напиши его название. Пример: вода."
    ),
    "habit_edit_not_found": "Не нашёл такое поле. Проверь название и попробуй ещё раз.",
    "habit_diary_fixed": "Поле «дневник» сохраняет подробный рассказ вашим языком: дополнения встраиваются по смыслу, команды боту не включаются. Исходный текст хранится отдельно. Поле можно удалить или добавить снова; правила обработки фиксированы.",
    "habit_edit_details": (
        "Текущие значения поля:\n"
        "• Название: *{name}*\n"
        "• Описание: {description}\n"
        "• Тип: {type}\n"
        "• Режим списка: {list_mode}\n"
        "• Варианты: {options}\n"
        "• Минимум: {minimum}\n"
        "• Максимум: {maximum}\n"
        "• По умолчанию: {default}"
    ),
    "habit_edit_attr_prompt": "Что изменить в поле *{name}*?",
    "habit_edit_name_prompt": "Введи новое название для поля *{name}*.",
    "habit_edit_name_invalid": "Название не подошло. Нужны буквы/цифры без пробелов. Пример: вода.",
    "habit_edit_name_taken": "Такое название уже есть. Придумай другое, например вода2.",
    "habit_edit_name_reserved": "Это служебное название. Выбери другое, например вода.",
    "habit_edit_description_prompt": "Введи новое описание для поля *{name}*.",
    "habit_edit_description_error": "Нужно короткое описание. Пример: «Стаканы воды».",
    "habit_edit_type_prompt": "Выбери новый тип для поля *{name}*.",
    "habit_edit_list_mode_prompt": "Выбери режим списка для поля *{name}*.",
    "habit_edit_list_options_prompt": (
        "Введи новые варианты списка для поля *{name}* через запятую."
    ),
    "habit_edit_list_options_error": (
        "Нужно минимум два варианта через запятую. Пример: дом, офис."
    ),
    "habit_edit_list_only": "Режим и варианты доступны только для типа list.",
    "habit_edit_min_not_numeric": "Минимум и максимум доступны только для числовых типов. Сначала измени тип.",
    "habit_edit_min_prompt_int": "Введи новый минимум (целое число) или '-' чтобы очистить.",
    "habit_edit_min_prompt_float": "Введи новый минимум (число) или '-' чтобы очистить.",
    "habit_edit_max_prompt_int": "Введи новый максимум (целое число) или '-' чтобы очистить.",
    "habit_edit_max_prompt_float": "Введи новый максимум (число) или '-' чтобы очистить.",
    "habit_edit_min_error": "Не похоже на число. Введи число или '-' чтобы очистить.",
    "habit_edit_max_error": "Не похоже на число. Введи число или '-' чтобы очистить.",
    "habit_edit_max_less_than_min": "Максимум не может быть меньше минимума ({min}).",
    "habit_add_default_prompt_int": "Введи значение по умолчанию (целое число) или '-' чтобы пропустить.",
    "habit_add_default_prompt_float": "Введи значение по умолчанию (число) или '-' чтобы пропустить.",
    "habit_add_default_prompt_bool": "Введи значение по умолчанию (да/нет) или '-' чтобы пропустить.",
    "habit_add_default_prompt_string": "Введи значение по умолчанию или '-' чтобы пропустить.",
    "habit_add_default_prompt_list_single": (
        "Выбери значение по умолчанию из списка: {options}. Или '-' чтобы пропустить."
    ),
    "habit_add_default_prompt_list_multiple": (
        "Выбери значения по умолчанию из списка: {options}. "
        "Можно несколько через запятую. Или '-' чтобы пропустить."
    ),
    "habit_edit_default_prompt_int": "Введи новое значение по умолчанию (целое число) или '-' чтобы очистить.",
    "habit_edit_default_prompt_float": "Введи новое значение по умолчанию (число) или '-' чтобы очистить.",
    "habit_edit_default_prompt_bool": "Введи новое значение по умолчанию (да/нет) или '-' чтобы очистить.",
    "habit_edit_default_prompt_string": "Введи новое значение по умолчанию или '-' чтобы очистить.",
    "habit_edit_default_prompt_list_single": (
        "Выбери новое значение по умолчанию из списка: {options}. Или '-' чтобы очистить."
    ),
    "habit_edit_default_prompt_list_multiple": (
        "Выбери новые значения по умолчанию из списка: {options}. "
        "Можно несколько через запятую. Или '-' чтобы очистить."
    ),
    "habit_list_mode_single": "один",
    "habit_list_mode_multiple": "несколько",
    "habit_default_error_number": "Не похоже на число. Введи число или '-' чтобы пропустить.",
    "habit_default_error_bool": "Не похоже на да/нет. Введи да/нет или '-' чтобы пропустить.",
    "habit_default_error_list": "Значение должно быть одним из вариантов: {options}.",
    "habit_default_error_list_multiple": "Значения должны быть из списка: {options}.",
    "habit_default_error_range_min": "Значение должно быть не меньше {min}.",
    "habit_default_error_range_max": "Значение должно быть не больше {max}.",
    "habit_default_error_range_between": "Значение должно быть от {min} до {max}.",
    "habit_updated": "✅ Поле обновлено: {name}",
    "habit_added": "Поле добавлено: {name}",
    "habit_removed": "Поле удалено: {name}",
    "habit_reset": "Схема привычек сброшена к стандартной.",
    "question_intro": "Текущие вопросы:\n{questions}\nЧто сделать?",
    "question_add_id_prompt": (
        "⭐️ *Шаг 1: Название*\n"
        "Короткое имя без пробелов. Примеры: *благодарность*, *фокус*."
    ),
    "question_add_text_prompt": "⭐️ *Шаг 2: Текст*\nНапиши текст вопроса.",
    "question_add_lang_prompt": "⭐️ *Шаг 3: Язык*\nВыбери язык вопроса: *ru*/*en* (по умолчанию текущий).",
    "question_add_active_prompt": "⭐️ *Шаг 4: Активен?*\nОтветь *yes/no* (по умолчанию *yes*).",
    "question_add_json_example": (
        "Можно сразу отправить JSON, пример:\n"
        "```json\n"
        '{"id":"gratitude","text":"За что ты благодарен?","language":"ru","active":true}\n'
        "```"
    ),
    "question_remove_prompt": "Выбери вопрос ниже, который удалить.",
    "question_added": "Вопрос добавлен: {id}",
    "question_removed": "Вопрос удалён: {id}",
    "question_reset": "Вопросы сброшены к стандартным.",
    "cancelled_config": "Настройка отменена.",
    "timezone_prompt": "Текущий пояс: {tz}. Отправь новый (например, Europe/Moscow, Asia/Jerusalem) или нажми Отмена.",
    "timezone_saved": "✅ Часовой пояс сохранён: {tz}",
    "timezone_error": "⚠ Не могу найти такой пояс. Попробуй: Europe/London, UTC, Asia/Jerusalem.",
    "reminder_prompt": (
        "Текущее время напоминания: {time}\n"
        "Отправь время в формате HH:MM (например, 21:00).\n"
        "Чтобы отключить, отправь off или выкл."
    ),
    "reminder_saved": "✅ Напоминание установлено на {time}.",
    "reminder_disabled": "🔕 Напоминания отключены.",
    "reminder_invalid_time": "Не понял время. Используй формат HH:MM, например 21:00.",
    "reminder_schedule_error": "⚠️ Не удалось запланировать напоминание. Попробуй ещё раз позже.",
    "reminder_message": "⏰ Напоминание: заполни дневник и привычки.",
    "reminders_on": "вкл",
    "reminders_off": "выкл",
    "reminders_overview": (
        "🔔 Напоминания\n\n"
        "Ежедневное напоминание: {daily_time}\n"
        "Умные напоминания: {smart_status}\n"
        "Время: {smart_times}\n"
        "Смена дня (rollover): {rollover}\n"
        "В этот день (год назад): {on_this_day_time}\n"
    ),
    "reminders_daily_btn": "Ежедневное",
    "reminders_smart_btn": "Умные",
    "reminders_on_this_day_btn": "🕰 В этот день",
    "reminders_disable_all_btn": "Отключить всё",
    "reminders_back_btn": "Назад",
    "reminders_disabled_all": "🔕 Все напоминания отключены.",
    "smart_nudges_overview": (
        "🤖 Умные напоминания\n\n"
        "Статус: {status}\n"
        "Время: {times}\n"
        "Смена дня (rollover): {rollover}\n\n"
        "До rollover я напоминаю за вчера, после rollover — за сегодня."
    ),
    "smart_nudges_enable_btn": "Включить",
    "smart_nudges_disable_btn": "Выключить",
    "smart_nudges_edit_times_btn": "Время",
    "smart_nudges_edit_rollover_btn": "Rollover",
    "smart_nudges_times_prompt": (
        "Отправь список времени в формате HH:MM через пробел или запятую.\n"
        "Пример: 09:00, 14:00, 20:00\n"
        "Отмена: /cancel"
    ),
    "smart_nudges_rollover_prompt": (
        "Отправь время rollover в формате HH:MM (по умолчанию {default}).\n"
        "До rollover я напоминаю за вчера, после rollover — за сегодня.\n"
        "Отмена: /cancel"
    ),
    "smart_nudges_enabled": "✅ Умные напоминания включены.",
    "smart_nudges_disabled": "🔕 Умные напоминания отключены.",
    "smart_nudges_saved": "✅ Настройки умных напоминаний сохранены.",
    "smart_nudges_invalid_time": "Не понял время. Используй формат HH:MM, например 09:00 14:00 20:00.",
    "smart_nudges_invalid_rollover": "Не понял rollover-время. Используй формат HH:MM, например 12:00.",
    "smart_nudges_schedule_error": "⚠️ Не удалось запланировать умные напоминания. Попробуй ещё раз позже.",
    "smart_nudge_missing_today": "⏰ Сегодня ещё нет записи привычек. Нажми «Записать» ниже.",
    "smart_nudge_missing_yesterday": "⏰ Вчера ещё нет записи привычек. Нажми «Записать» ниже.",
    "smart_nudge_log_now": "📝 Записать",
    "smart_nudge_disable": "🔕 Отключить",
    "on_this_day_prompt": (
        "🕰 В этот день — напоминания о записях годовой давности.\n"
        "Текущее время: {time}\n"
        "Отправь время в формате HH:MM (например, 09:00).\n"
        "Чтобы отключить, отправь off или выкл."
    ),
    "on_this_day_saved": "✅ Напоминания «В этот день» включены на {time}.",
    "on_this_day_disabled": "🔕 Напоминания «В этот день» отключены.",
    "on_this_day_schedule_error": "⚠️ Не удалось запланировать напоминания «В этот день». Попробуй ещё раз позже.",
    "on_this_day_empty": "🕰 Пока нечего вспоминать — в этот день записей ещё нет.",
    "config_menu": "⚙️ Настройки",
    "feedback_prompt": "Напиши, что можно улучшить или что не работает. Я сохраню отзыв.",
    "feedback_saved": "✅ Спасибо! Отзыв сохранён.",
    "feedback_error": "⚠️ Не удалось сохранить отзыв (Firestore недоступен). Попробуй позже.",
    "main_menu": "Главное меню",
    "records_menu": "📓 Записи — что хочешь записать?",
    "review_menu": "📊 Обзор — что хочешь посмотреть?",
    "tools_menu": "🧰 Инструменты — выбери действие.",
    "menu_finish_current": (
        "Сначала заверши текущее действие или отмени его кнопкой «Отмена» либо /cancel. "
        "Затем можно перейти в другой раздел."
    ),
    "admin_denied": "Эта команда доступна только администратору.",
    "admin_menu": "Админ-меню",
    "admin_storage_unavailable": "⚠️ Хранилище недоступно.",
    "admin_analytics_unavailable": "⚠️ Статистика пока недоступна.",
    "admin_no_feedback": "Пока нет отзывов.",
    "admin_feedback_title": "Последние отзывы:",
    "admin_broadcast_prompt": "Отправь текст рассылки. Отмена: /cancel",
    "admin_broadcast_preview": "Предпросмотр рассылки:\n\n{text}\n\nОтправить всем пользователям?",
    "admin_broadcast_cancelled": "Рассылка отменена.",
    "admin_broadcast_empty": "Текст пустой. Отправь сообщение для рассылки или /cancel.",
    "admin_broadcast_done": "✅ Рассылка завершена. Отправлено: {sent}. Ошибок: {failed}.",
    "admin_stats": (
        "📊 Статистика\n"
        "Пользователей: {users_total}\n"
        "С подключенной таблицей: {users_with_sheet}\n"
        "Привычки: {habits}\n"
        "Сны: {dream}\n"
        "Мысли: {thought}\n"
        "Рефлексии: {reflection}"
    ),
    "admin_period_stats": (
        "📊 {period}\n"
        "Активных пользователей: {active_users}\n"
        "Новых пользователей: {new_users}\n"
        "Пользователей с таблицей: {users_with_sheet}\n"
        "Сохранений: {feature_total}\n"
        "Привычки: {habits}\n"
        "Сны: {dream}\n"
        "Мысли: {thought}\n"
        "Рефлексии: {reflection}\n"
        "Голосовые: {voice}\n"
        "Отзывы: {feedback}\n"
        "Команды: {commands}\n"
        "Рассылки: {broadcasts} (отправлено {broadcast_sent}, ошибок {broadcast_failed})"
    ),
    "admin_user_stats": (
        "👥 Пользователи\n"
        "Всего: {users_total}\n"
        "С таблицей: {users_with_sheet}\n"
        "Новые сегодня: {new_today}\n"
        "Новые за неделю: {new_week}\n"
        "Новые за месяц: {new_month}\n"
        "Новые за 30 дней: {new_last_30}"
    ),
    "reset_prompt": (
        "⚠️ Удалит профиль и настройки бота, завершит сессию и отключит напоминания. "
        "Записи в Google Sheets, ранее отправленные отзывы и статистика "
        "использования сохранятся.\n\nПродолжить?"
    ),
    "reset_done": (
        "✅ Профиль, настройки и сессия удалены, напоминания отключены. "
        "Нажми /start, чтобы настроиться заново."
    ),
    "reset_cancelled": "✖ Сброс отменён.",
}

# Message templates (English)
MESSAGES_EN = {
    "diary_integration_failed": "Automatic processing failed. All original material is retained in the draft; the addition is kept verbatim as a separate paragraph. Fields may need review. Check the full text before saving, or choose “No” and add to the draft to process it again.",
    "transcription_prompt": (
        "🎙 Send or forward up to 10 voice messages, audio files, or videos. "
        "The combined duration can be up to 60 minutes. Press Transcribe when finished."
    ),
    "transcription_resumed": "Collection resumed: {count} of {max_items} added.",
    "transcription_processing": "This batch is already being transcribed. I will send the result here.",
    "transcription_retry_ready": (
        "Your {count}-item batch is saved, but its job has not started yet. "
        "Press Transcribe to retry."
    ),
    "transcription_added": "✅ Added {count} of {max_items} · {duration} total.",
    "transcription_duplicate": "That message is already in this batch.",
    "transcription_too_large": "That file is too large. The maximum is 20 MB.",
    "transcription_duration_limit": "That would exceed the 60-minute batch limit, so it was not added.",
    "transcription_full": "This batch already contains 10 messages.",
    "transcription_empty": "Send at least one voice message, audio file, or video first.",
    "transcription_cleared": "The batch is clear. You can send new messages.",
    "transcription_cancelled": "Transcription cancelled.",
    "transcription_queued": "⏳ Transcribing {count} messages in the background. I will send the result here.",
    "transcription_enqueue_error": "I could not start transcription. Your batch is saved—please try again.",
    "transcription_collecting_only": "I am currently collecting media for transcription. Send voice, audio, or video, or use a button below.",
    "transcription_result_title": "🎙 Transcription",
    "transcription_item_failed": "This file could not be transcribed.",
    "transcription_result_file": "The transcription is ready and attached as a text file.",
    "welcome": (
        "Hello! I help you keep a diary and track habits.\n\n"
        "Start by connecting your Google Sheet so I can save entries:\n"
        "1) Open ⚙️ Config → 📊 Sheet and paste the Sheet link or ID.\n"
        "2) Add your own habit fields: ⚙️ Config → 📋 Habit Fields (metrics you want to track).\n"
        "3) Add reflection questions: ⚙️ Config → ❓ Questions (I'll ask them when you tap Reflection).\n\n"
        "What I can do:\n"
        "• Habits — diary + habits with date selection\n"
        "• Dream — log a dream\n"
        "• Thought — quick note\n"
        "• Reflection — answer custom questions\n"
        "• Reminders — daily reminders (via Config)\n"
        "• Config — set Google Sheet and fields\n\n"
        "Tap a button below to start."
    ),
    "sheet_reminder": "Please set your Google Sheet via Config -> Sheet first.",
    "habits_restart": "I lost the selected date. Start again.",
    "dream_restart": "Start over with Dream button.",
    "thought_restart": "Start over with Thought button.",
    "reflect_restart": "Start over with Reflection button.",
    "select_date": "Which date do you want to record?",
    "date_custom_prompt": "Enter a date as YYYY-MM-DD (or dd.mm.yyyy).",
    "date_parse_error": "Couldn't parse the date. Use YYYY-MM-DD or dd.mm.yyyy.",
    "habit_fields_hint": "I'll look for these fields:\n{fields}",
    "habit_fields_hint_empty": "No habit fields yet. Just describe your day.",
    "describe_day": "Describe your day for {date} using text or voice.",
    "habits_existing_prompt": "You already have a record for {date}. Append to it or rewrite it?",
    "processing": "⏳ Processing...",
    "saving_data": "💾 Saving data...",
    "confirm_entry": "📝 Draft\nReview the draft below and confirm.",
    "saved_success": "✅ Saved!",
    "cancelled": "✖ Cancelled.",
    "habits_update_prompt": "✏️ Send more text. I'll add it to the previous draft.",
    "week_analysis_title": "📊 Week Analysis",
    "week_analysis_not_enough": "Not enough data for the last 7 completed days. Only {count} days found.",
    "confirm_generic": "Review and confirm:",
    "error_occurred": "⚠ An error occurred. Please try again.",
    "session_expired": "Session expired — please restart with /start or retry the command.",
    "sheet_not_configured": "⚠ Please configure Google Sheet first.",
    "sheet_detected": "🔎 Looks like a Google Sheet link. Let’s set it up.",
    "ask_sheet": (
        "Send a Google Sheet link or ID to store your data.\n"
        "Required sharing: \"General access → Restricted\" and grant the bot Editor access."
    ),
    "sheet_permission_error": (
        "⚠ I can’t write to this sheet. "
        "Set \"General access → Restricted\" and grant the bot Editor access."
    ),
    "sheet_write_error": "⚠ Couldn't write to the sheet. Check access and try again.",
    "external_timeout_error": "⚠ The service timed out. Please try again in a minute.",
    "external_response_error": "⚠ The service returned an invalid response. Please try again.",
    "voice_transcription_error": "⚠ Couldn't transcribe the audio. Please send text.",
    "voice_download_error": "⚠ Couldn't download the voice message. Please retry or send text.",
    "voice_too_large": (
        "⚠ This voice message is too large. "
        "Telegram lets bots download up to 20 MB. Please send a shorter recording."
    ),
    "sheet_saved": "✅ Google Sheet saved.",
    "sheet_url_invalid": "That doesn’t look like a Sheet link or ID.",
    "sheet_already_claimed": (
        "⚠ This sheet is already connected to another account.\n"
        "Use the original Telegram account, contact the administrator, or create a new sheet."
    ),
    "sheet_private_chat_required": "You can link a spreadsheet only in a private chat with the bot.",
    "sheet_link_challenge": (
        "Create a tab called Bot Verification in this spreadsheet and paste this code into A1:\n\n"
        "{code}\n\nSend “Verify” here within 10 minutes. "
        "You can clear the cell after linking."
    ),
    "sheet_link_expired": "The code expired. Send the spreadsheet link again.",
    "sheet_link_proof_missing": (
        "The code did not match. Check A1 on the Bot Verification tab "
        "in the same spreadsheet, then send “Verify” again."
    ),
    "sheet_base_url_notice": "Using base link: {url}",
    "config_cancelled": "Setup cancelled.",
    "language_prompt": "Choose your language.",
    "language_saved": "✅ Language saved.",
    "empty_value": "none",
    "dream_prompt": "Describe your dream (text or voice).",
    "dream_saved": "✅ Dream saved.",
    "thought_prompt": "Share your thought or note (text/voice).",
    "thought_saved": "✅ Thought saved.",
    "no_reflection_questions": "No reflection questions yet. Add them in /config.",
    "reflect_intro": "Answer the questions with text or voice, using multiple messages if needed. Questions:\n{questions}",
    "reflect_done": "✅ Answers saved.",
    "reflect_seeded": "Added default questions.",
    "llm_disabled": "LLM disabled — using raw answers where possible.",
    "voice_disabled": "Voice not available (no STT key). Please send text.",
    "voice_transcribed": "Voice transcription: {text}",
    "video_transcribed": "Video transcription: {text}",
    "video_disabled": "Video transcription is unavailable. Please try again later.",
    "video_too_large": "The video is too large to download. The maximum is 20 MB.",
    "video_download_error": "⚠ Couldn't download the video. Please try again.",
    "video_transcription_error": "⚠ Couldn't transcribe the video. Please try again.",
    "entry_collect_intro": "Send one or more parts as text or voice. Press Done when the entry is complete.",
    "entry_collect_status": "🧩 Collecting entry\nParts: {count}\nSize: {length} / {limit}",
    "entry_collect_too_large": "⚠ This part exceeds the combined limit of {limit}. Earlier parts are still saved.",
    "entry_collect_empty": "Send at least one entry part first.",
    "entry_collect_undo_empty": "There is nothing to undo yet.",
    "entry_collect_processing": "⏳ Processing the collected entry...",
    "entry_collect_failed": "⚠ I couldn't process the entry. Its text is saved; retry, start over, or cancel.",
    "help": (
        "🤖 *Help*\n\n"
        "I help track habits and diary entries in Google Sheets.\n\n"
        "📎 *Commands*:\n"
        "• 📝 *Habits* — log your day (I'll ask date). Text or voice.\n"
        "• 😴 *Dream* — log a dream.\n"
        "• 💭 *Thought* — quick note.\n"
        "• 🤔 *Reflection* — answer Q&A check-ins.\n"
        "• 🔔 *Reminders* — daily reminders (Config → 🔔 Reminders).\n"
        "• ⚙️ *Config* — setup Sheet and custom fields.\n\n"
        "Main menu: 📓 *Records*, 📊 *Review*, 🧰 *Tools*, ⚙️ *Config*.\n"
        "Habits / Day, Dream, Thought, and Reflection are in 📓 *Records*.\n"
        "Week Analysis and On this day are in 📊 *Review*.\n"
        "Transcription and Help are in 🧰 *Tools*.\n\n"
        "To stop the current action, press ❌ *Cancel* or send /cancel."
    ),
    "habit_config_intro": (
        "Current fields:\n{fields}\n\n"
        "What do you want to do?\n"
        "• ➕ Add a field (simple steps)\n"
        "• ✏️ Edit a field\n"
        "• ➖ Remove a field\n"
        "• ↩️ Reset to defaults\n"
        "• 📦 Add many at once (JSON, advanced)\n\n"
        "Examples:\n"
        "• water — number 0–20\n"
        "• mood — text\n"
        "• pain — number 0–10\n"
        "• vitamins — yes/no\n"
        "• coffee — number 0.0–5.0\n\n"
        "Tap a button below."
    ),
    "habit_add_name_prompt": (
        "⭐️ *Step 1: Name*\n"
        "Short label, letters/numbers only, no spaces. Example: *water* or *mood*.\n"
        "To add many fields, tap 📦 JSON."
    ),
    "habit_add_name_invalid": "That name doesn't work. Use letters/numbers only, no spaces. Example: water.",
    "habit_add_name_taken": "That name is already used. Pick another, e.g., water2.",
    "habit_add_name_reserved": "That name is reserved. Pick another, e.g., water.",
    "habit_add_description_prompt": (
        "⭐️ *Step 2: Description*\n"
        "Tell me what this field means. Example: \"Glasses of water\"."
    ),
    "habit_add_description_error": "Please send a short description. Example: \"Glasses of water\".",
    "habit_add_type_prompt": (
        "⭐️ *Step 3: Type of value*\n"
        "Choose one:\n"
        "• string — text (e.g., mood)\n"
        "• int — whole number (e.g., 3)\n"
        "• float — decimal (e.g., 2.5)\n"
        "• bool — yes/no (e.g., took vitamins)\n"
        "• list — choose from a list (e.g., work place)\n\n"
        "Tap a button below."
    ),
    "habit_add_type_error": (
        "I didn't understand the type. Use a button or send: string, int, float, bool, or list. Example: int."
    ),
    "habit_add_list_mode_prompt": (
        "⭐️ *Step 4: List mode*\n"
        "Choose single value or multiple values."
    ),
    "habit_add_list_options_prompt": (
        "⭐️ *Step 5: Options*\n"
        "Send options separated by commas. Example: home, office, holiday."
    ),
    "habit_add_list_options_error": (
        "Please send at least two options separated by commas. Example: home, office."
    ),
    "habit_add_min_prompt_int": (
        "⭐️ *Step 4: Minimum (optional)*\n"
        "Send the smallest whole number, e.g., 0. Or '-' to skip."
    ),
    "habit_add_min_prompt_float": (
        "⭐️ *Step 4: Minimum (optional)*\n"
        "Send the smallest number, e.g., 0.5. Or '-' to skip."
    ),
    "habit_add_min_error": "That doesn't look like a number. Send a number (e.g., 0 or 0.5) or '-' to skip.",
    "habit_add_max_prompt_int": (
        "⭐️ *Step 5: Maximum (optional)*\n"
        "Send the largest whole number, e.g., 10. Or '-' to skip."
    ),
    "habit_add_max_prompt_float": (
        "⭐️ *Step 5: Maximum (optional)*\n"
        "Send the largest number, e.g., 10.5. Or '-' to skip."
    ),
    "habit_add_max_error": "That doesn't look like a number. Send a number (e.g., 10 or 10.5) or '-' to skip.",
    "habit_add_max_less_than_min": (
        "Max can't be smaller than min ({min}). Send a number >= {min} or '-' to skip."
    ),
    "habit_json_prompt": (
        "Want to add many fields at once? You can send JSON (advanced).\n"
        "Example (you can copy):\n"
        "```json\n"
        "[\n"
        "  {\n"
        '    "name": "water",\n'
        '    "description": "Glasses of water",\n'
        '    "type": "int",\n'
        '    "minimum": 0,\n'
        '    "maximum": 20,\n'
        '    "required": true\n'
        "  },\n"
        "  {\n"
        '    "name": "mood",\n'
        '    "description": "How you feel",\n'
        '    "type": "string",\n'
        '    "required": true\n'
        "  }\n"
        "]\n"
        "```"
    ),
    "habit_json_error": (
        "Couldn't read that JSON. Please follow the example and try again. "
        "If it's too much, use ➕ Add."
    ),
    "habit_json_result_added": "✅ Added fields: {added}",
    "habit_json_result_skipped": "⚠️ Skipped (already exist or base): {skipped}",
    "habit_json_result_none": "No fields added. Check the JSON example or use ➕ Add.",
    "habit_remove_prompt": (
        "Current custom fields:\n{fields}\n"
        "Tap a field button or send its name. Example: water."
    ),
    "habit_remove_error": "I couldn't find that field. Check the name and try again. Example: water.",
    "habit_edit_prompt": "Choose a field to edit or send its name. Example: water.",
    "habit_edit_not_found": "I couldn't find that field. Check the name and try again.",
    "habit_diary_fixed": "The diary field preserves your detailed story and voice, integrates additions and omits bot commands. Original input is stored separately. You can remove or add the field; processing rules are fixed.",
    "habit_edit_details": (
        "Current field details:\n"
        "• Name: *{name}*\n"
        "• Description: {description}\n"
        "• Type: {type}\n"
        "• List mode: {list_mode}\n"
        "• Options: {options}\n"
        "• Min: {minimum}\n"
        "• Max: {maximum}\n"
        "• Default: {default}"
    ),
    "habit_edit_attr_prompt": "What do you want to edit in *{name}*?",
    "habit_edit_name_prompt": "Send a new name for *{name}*.",
    "habit_edit_name_invalid": "That name doesn't work. Use letters/numbers only, no spaces. Example: water.",
    "habit_edit_name_taken": "That name is already used. Pick another, e.g., water2.",
    "habit_edit_name_reserved": "That name is reserved. Pick another, e.g., water.",
    "habit_edit_description_prompt": "Send a new description for *{name}*.",
    "habit_edit_description_error": "Please send a short description. Example: \"Glasses of water\".",
    "habit_edit_type_prompt": "Choose a new type for *{name}*.",
    "habit_edit_list_mode_prompt": "Choose list mode for *{name}*.",
    "habit_edit_list_options_prompt": (
        "Send new options for *{name}* separated by commas."
    ),
    "habit_edit_list_options_error": (
        "Please send at least two options separated by commas. Example: home, office."
    ),
    "habit_edit_list_only": "Mode/options are only available for list type.",
    "habit_edit_min_not_numeric": "Min/max only work for numeric types. Change the type first.",
    "habit_edit_min_prompt_int": "Send a new minimum (whole number) or '-' to clear.",
    "habit_edit_min_prompt_float": "Send a new minimum (number) or '-' to clear.",
    "habit_edit_max_prompt_int": "Send a new maximum (whole number) or '-' to clear.",
    "habit_edit_max_prompt_float": "Send a new maximum (number) or '-' to clear.",
    "habit_edit_min_error": "That doesn't look like a number. Send a number or '-' to clear.",
    "habit_edit_max_error": "That doesn't look like a number. Send a number or '-' to clear.",
    "habit_edit_max_less_than_min": "Max can't be smaller than min ({min}).",
    "habit_add_default_prompt_int": "Send a default value (whole number) or '-' to skip.",
    "habit_add_default_prompt_float": "Send a default value (number) or '-' to skip.",
    "habit_add_default_prompt_bool": "Send a default value (yes/no) or '-' to skip.",
    "habit_add_default_prompt_string": "Send a default value or '-' to skip.",
    "habit_add_default_prompt_list_single": (
        "Choose a default value from: {options}. Or '-' to skip."
    ),
    "habit_add_default_prompt_list_multiple": (
        "Choose default values from: {options}. You can send multiple separated by commas. "
        "Or '-' to skip."
    ),
    "habit_edit_default_prompt_int": "Send a new default value (whole number) or '-' to clear.",
    "habit_edit_default_prompt_float": "Send a new default value (number) or '-' to clear.",
    "habit_edit_default_prompt_bool": "Send a new default value (yes/no) or '-' to clear.",
    "habit_edit_default_prompt_string": "Send a new default value or '-' to clear.",
    "habit_edit_default_prompt_list_single": (
        "Choose a new default value from: {options}. Or '-' to clear."
    ),
    "habit_edit_default_prompt_list_multiple": (
        "Choose new default values from: {options}. You can send multiple separated by commas. "
        "Or '-' to clear."
    ),
    "habit_list_mode_single": "single",
    "habit_list_mode_multiple": "multiple",
    "habit_default_error_number": "That doesn't look like a number. Send a number or '-' to skip.",
    "habit_default_error_bool": "That doesn't look like yes/no. Send yes/no or '-' to skip.",
    "habit_default_error_list": "Value must be one of: {options}.",
    "habit_default_error_list_multiple": "Values must be from: {options}.",
    "habit_default_error_range_min": "Value must be at least {min}.",
    "habit_default_error_range_max": "Value must be at most {max}.",
    "habit_default_error_range_between": "Value must be between {min} and {max}.",
    "habit_updated": "✅ Field updated: {name}",
    "habit_added": "Field added: {name}",
    "habit_removed": "Field removed: {name}",
    "habit_reset": "Habit schema reset to defaults.",
    "question_intro": "Current questions:\n{questions}\nWhat would you like to do?",
    "question_add_id_prompt": (
        "⭐️ *Step 1: Name*\n"
        "Short name, no spaces. Examples: *gratitude*, *focus*."
    ),
    "question_add_text_prompt": "⭐️ *Step 2: Text*\nSend the question text.",
    "question_add_lang_prompt": "⭐️ *Step 3: Language*\nChoose *en*/*ru* (defaults to your current language).",
    "question_add_active_prompt": "⭐️ *Step 4: Active?*\nReply *yes/no* (default *yes*).",
    "question_add_json_example": (
        "You can also send full JSON, e.g.\n"
        "```json\n"
        '{"id":"gratitude","text":"What are you grateful for?","language":"en","active":true}\n'
        "```"
    ),
    "question_remove_prompt": "Pick a question below to remove.",
    "question_added": "Question added: {id}",
    "question_removed": "Question removed: {id}",
    "question_reset": "Questions reset to defaults.",
    "cancelled_config": "Setup cancelled.",
    "timezone_prompt": "Current: {tz}. Send new timezone (e.g. Europe/London, Asia/Jerusalem) or Cancel.",
    "timezone_saved": "✅ Timezone saved: {tz}",
    "timezone_error": "⚠ Unknown timezone. Try: Europe/London, UTC, Asia/Jerusalem.",
    "reminder_prompt": (
        "Current reminder time: {time}\n"
        "Send time as HH:MM (e.g., 21:00).\n"
        "To disable, send off or disable."
    ),
    "reminder_saved": "✅ Reminder set for {time}.",
    "reminder_disabled": "🔕 Reminders disabled.",
    "reminder_invalid_time": "Couldn't parse time. Use HH:MM, e.g., 21:00.",
    "reminder_schedule_error": "⚠️ Couldn't schedule the reminder. Please try again later.",
    "reminder_message": "⏰ Reminder: log your day and habits.",
    "reminders_on": "on",
    "reminders_off": "off",
    "reminders_overview": (
        "🔔 Reminders\n\n"
        "Daily reminder: {daily_time}\n"
        "Smart nudges: {smart_status}\n"
        "Times: {smart_times}\n"
        "Rollover: {rollover}\n"
        "On this day (year ago): {on_this_day_time}\n"
    ),
    "reminders_daily_btn": "Daily",
    "reminders_smart_btn": "Smart nudges",
    "reminders_on_this_day_btn": "🕰 On this day",
    "reminders_disable_all_btn": "Disable all",
    "reminders_back_btn": "Back",
    "reminders_disabled_all": "🔕 All reminders disabled.",
    "smart_nudges_overview": (
        "🤖 Smart nudges\n\n"
        "Status: {status}\n"
        "Times: {times}\n"
        "Rollover: {rollover}\n\n"
        "Before rollover I remind for yesterday; after rollover for today."
    ),
    "smart_nudges_enable_btn": "Enable",
    "smart_nudges_disable_btn": "Disable",
    "smart_nudges_edit_times_btn": "Times",
    "smart_nudges_edit_rollover_btn": "Rollover",
    "smart_nudges_times_prompt": (
        "Send times as HH:MM separated by spaces or commas.\n"
        "Example: 09:00, 14:00, 20:00\n"
        "Cancel: /cancel"
    ),
    "smart_nudges_rollover_prompt": (
        "Send rollover time as HH:MM (default {default}).\n"
        "Before rollover I remind for yesterday; after rollover for today.\n"
        "Cancel: /cancel"
    ),
    "smart_nudges_enabled": "✅ Smart nudges enabled.",
    "smart_nudges_disabled": "🔕 Smart nudges disabled.",
    "smart_nudges_saved": "✅ Smart nudges settings saved.",
    "smart_nudges_invalid_time": "Couldn't parse time(s). Use HH:MM, e.g. 09:00 14:00 20:00.",
    "smart_nudges_invalid_rollover": "Couldn't parse rollover time. Use HH:MM, e.g. 12:00.",
    "smart_nudges_schedule_error": "⚠️ Couldn't schedule smart nudges. Please try again later.",
    "smart_nudge_missing_today": "⏰ No habits logged for today yet. Tap “Log now” below.",
    "smart_nudge_missing_yesterday": "⏰ No habits logged for yesterday yet. Tap “Log now” below.",
    "smart_nudge_log_now": "📝 Log now",
    "smart_nudge_disable": "🔕 Disable",
    "on_this_day_prompt": (
        "🕰 On this day — pushes memories from a year (or more) ago.\n"
        "Current time: {time}\n"
        "Send time as HH:MM (e.g., 09:00).\n"
        "To disable, send off or disable."
    ),
    "on_this_day_saved": "✅ On this day push set for {time}.",
    "on_this_day_disabled": "🔕 On this day push disabled.",
    "on_this_day_schedule_error": "⚠️ Couldn’t schedule the On this day push. Please try again later.",
    "on_this_day_empty": "🕰 Nothing to remember yet — no entries for this day in past years.",
    "config_menu": "⚙️ Settings",
    "feedback_prompt": "Share what could be improved or what doesn’t work. I’ll save your feedback.",
    "feedback_saved": "✅ Thanks! Your feedback was saved.",
    "feedback_error": "⚠️ Couldn't save feedback (Firestore unavailable). Please try again later.",
    "main_menu": "Main Menu",
    "records_menu": "📓 Records — what would you like to record?",
    "review_menu": "📊 Review — what would you like to see?",
    "tools_menu": "🧰 Tools — choose an action.",
    "menu_finish_current": (
        "Finish the current action first, or cancel it with the Cancel button or /cancel. "
        "Then you can open another section."
    ),
    "admin_denied": "This command is only available to admins.",
    "admin_menu": "Admin menu",
    "admin_storage_unavailable": "⚠️ Storage is unavailable.",
    "admin_analytics_unavailable": "⚠️ Analytics are not available yet.",
    "admin_no_feedback": "No feedback yet.",
    "admin_feedback_title": "Recent feedback:",
    "admin_broadcast_prompt": "Send the broadcast text. Cancel: /cancel",
    "admin_broadcast_preview": "Broadcast preview:\n\n{text}\n\nSend this to all users?",
    "admin_broadcast_cancelled": "Broadcast cancelled.",
    "admin_broadcast_empty": "The message is empty. Send broadcast text or /cancel.",
    "admin_broadcast_done": "✅ Broadcast complete. Sent: {sent}. Failed: {failed}.",
    "admin_stats": (
        "📊 Stats\n"
        "Users: {users_total}\n"
        "Users with sheet: {users_with_sheet}\n"
        "Habits: {habits}\n"
        "Dreams: {dream}\n"
        "Thoughts: {thought}\n"
        "Reflections: {reflection}"
    ),
    "admin_period_stats": (
        "📊 {period}\n"
        "Active users: {active_users}\n"
        "New users: {new_users}\n"
        "Users with sheet: {users_with_sheet}\n"
        "Saved entries: {feature_total}\n"
        "Habits: {habits}\n"
        "Dreams: {dream}\n"
        "Thoughts: {thought}\n"
        "Reflections: {reflection}\n"
        "Voice messages: {voice}\n"
        "Feedback: {feedback}\n"
        "Commands: {commands}\n"
        "Broadcasts: {broadcasts} (sent {broadcast_sent}, failed {broadcast_failed})"
    ),
    "admin_user_stats": (
        "👥 Users\n"
        "Total: {users_total}\n"
        "With sheet: {users_with_sheet}\n"
        "New today: {new_today}\n"
        "New this week: {new_week}\n"
        "New this month: {new_month}\n"
        "New last 30 days: {new_last_30}"
    ),
    "reset_prompt": (
        "⚠️ This removes your bot profile and settings, ends the session, and cancels reminders. "
        "Existing Google Sheets rows, previously submitted feedback, and usage analytics "
        "are retained.\n\nProceed?"
    ),
    "reset_done": (
        "✅ Bot profile, settings, and session removed, and reminders cancelled. "
        "Use /start to set up again."
    ),
    "reset_cancelled": "✖ Reset cancelled.",
}
