import telebot
from telebot import types

TOKEN = "8541101500:AAFL29JuEfwlJsFY1paWb7VDBGDcuxB3yHU"
ADMIN_ID = 1843542735
bot = telebot.TeleBot(TOKEN)

users = {}
waiting_queue = []
active_chats = {}

genders = ["Мужской ♂️", "Женский ♀️"]
ages = list(range(7, 100))
interests = ["⚽ Спорт", "🎵 Музыка", "🎬 Кино", "📚 Книги", "✈️ Путешествия", "🎮 Игры", "💻 Технологии", "🍕 Еда"]

# ===== Главное меню =====
def main_menu_markup():
    menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
    menu.add("👤 Новый собеседник")
    menu.add("⚙ Настройки", "📢 Информация")
    return menu

# ===== Меню Настроек =====
def settings_menu_markup():
    menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
    menu.add("📝 Изменить пол", "🎂 Изменить возраст")
    menu.add("💖 Изменить интересы", "🔙 Назад")
    return menu

# ===== Меню Информации =====
def info_menu_markup():
    menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
    menu.add("🔙 Назад")
    return menu

# ===== Старт =====
@bot.message_handler(commands=['start'])
def start(message):
    users[message.from_user.id] = {}
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for g in genders:
        markup.add(g)
    bot.send_message(message.chat.id, "👋 Привет! Выбери свой пол:", reply_markup=markup)
    bot.send_message(ADMIN_ID, f"{message.from_user.full_name} запустил бота")

# ===== Пол =====
@bot.message_handler(func=lambda m: m.text in genders)
def handle_gender(message):
    users[message.from_user.id]['gender'] = message.text
    bot.send_message(ADMIN_ID, f"{message.from_user.full_name} выбрал пол: {message.text}")
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    row = []
    for age in ages:
        row.append(types.KeyboardButton(str(age)))
        if len(row) == 10:
            markup.row(*row)
            row = []
    if row:
        markup.row(*row)
    bot.send_message(message.chat.id, "🎂 Выбери свой возраст:", reply_markup=markup)

# ===== Возраст =====
@bot.message_handler(func=lambda m: m.text.isdigit() and 7 <= int(m.text) <= 99)
def handle_age(message):
    users[message.from_user.id]['age'] = int(message.text)
    bot.send_message(ADMIN_ID, f"{message.from_user.full_name} выбрал возраст: {message.text}")
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = [types.InlineKeyboardButton(text=i, callback_data=f"interest_{i}") for i in interests]
    markup.add(*buttons)
    bot.send_message(message.chat.id, "💖 Выбери интересы (можно несколько):", reply_markup=markup)

# ===== Интересы =====
@bot.callback_query_handler(func=lambda c: c.data.startswith("interest_"))
def handle_interest(call):
    user_id = call.from_user.id
    interest = call.data.split("_")[1]
    if 'interests' not in users[user_id]:
        users[user_id]['interests'] = []
    if interest not in users[user_id]['interests']:
        users[user_id]['interests'].append(interest)

    interests_list = users[user_id]['interests']
    text = ""
    for i in range(0, len(interests_list), 2):
        text += " | ".join(interests_list[i:i+2]) + "\n"

    bot.send_message(call.message.chat.id,
                     f"🎯 Выбраны интересы:\n{text}\nНажми 👤 Новый собеседник чтобы найти собеседника 🤝",
                     reply_markup=main_menu_markup())
    bot.send_message(ADMIN_ID, f"{call.from_user.full_name} выбрал интересы:\n{text}")

# ===== Новый собеседник =====
@bot.message_handler(func=lambda m: m.text == "👤 Новый собеседник")
def new_partner(message):
    user_id = message.from_user.id
    if user_id in active_chats:
        bot.send_message(message.chat.id, "💬 Вы уже в чате!")
        return
    if user_id in waiting_queue:
        bot.send_message(message.chat.id, "⏳ Вы уже ожидаете собеседника.")
        return

    if len(waiting_queue) == 0:
        waiting_queue.append(user_id)
        wait_menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
        wait_menu.add("🛑 Отменить поиск")
        bot.send_message(message.chat.id, "⏳ Ожидаем собеседника...", reply_markup=wait_menu)
        bot.send_message(ADMIN_ID, f"{message.from_user.full_name} ждёт собеседника")
    else:
        partner_id = waiting_queue.pop(0)
        active_chats[user_id] = partner_id
        active_chats[partner_id] = user_id
        chat_menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
        chat_menu.add("🛑 Закончить диалог")
        bot.send_message(user_id, "🎉 Собеседник найден! Начните общение 💬", reply_markup=chat_menu)
        bot.send_message(partner_id, "🎉 Собеседник найден! Начните общение 💬", reply_markup=chat_menu)
        bot.send_message(ADMIN_ID, f"{users[user_id].get('gender')} и {users[partner_id].get('gender')} соединены для чата!")

# ===== Отмена ожидания =====
@bot.message_handler(func=lambda m: m.text == "🛑 Отменить поиск")
def cancel_wait(message):
    user_id = message.from_user.id
    if user_id in waiting_queue:
        waiting_queue.remove(user_id)
        remove_markup = types.ReplyKeyboardRemove()
        bot.send_message(message.chat.id, "✅ Поиск собеседника отменён", reply_markup=remove_markup)
        bot.send_message(message.chat.id, "Вы в главном меню:", reply_markup=main_menu_markup())
        bot.send_message(ADMIN_ID, f"{message.from_user.full_name} отменил поиск собеседника")
    else:
        bot.send_message(message.chat.id, "⛔ Вы не в очереди ожидания", reply_markup=main_menu_markup())

# ===== Чат =====
@bot.message_handler(func=lambda m: True)
def chat_handler(message):
    user_id = message.from_user.id
    text = message.text

    # Завершить диалог
    if text == "🛑 Закончить диалог":
        stop_chat(user_id)
        return

    # Переписка с собеседником
    if user_id in active_chats:
        partner_id = active_chats[user_id]
        try:
            bot.send_message(partner_id, f"💬 Собеседник: {text}")
        except:
            bot.send_message(user_id, "❌ Ошибка отправки. Собеседник вышел.")
    else:
        if text in ["⚙ Настройки", "📢 Информация"]:
            handle_menu_buttons(message)
        else:
            bot.send_message(message.chat.id, "👆 Нажми 👤 Новый собеседник чтобы начать чат!", reply_markup=main_menu_markup())

# ===== Меню Настройки и Информация =====
def handle_menu_buttons(message):
    user_id = message.from_user.id
    if message.text == "⚙ Настройки":
        bot.send_message(user_id, "🔧 Меню настроек:", reply_markup=settings_menu_markup())
    elif message.text == "📢 Информация":
        info_text = (
            "🤖 Этот бот позволяет общаться с другими пользователями анонимно.\n"
            "💬 Нажмите 👤 Новый собеседник чтобы начать чат.\n"
            "🛑 В любой момент можно завершить диалог кнопкой или командой /stop.\n"
            "🎯 Настройки позволяют менять пол, возраст и интересы."
        )
        bot.send_message(user_id, info_text, reply_markup=info_menu_markup())

# ===== Настройки =====
@bot.message_handler(func=lambda m: m.text in ["📝 Изменить пол", "🎂 Изменить возраст", "💖 Изменить интересы", "🔙 Назад"])
def handle_settings(message):
    user_id = message.from_user.id
    if message.text == "📝 Изменить пол":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        for g in genders:
            markup.add(g)
        bot.send_message(user_id, "Выберите новый пол:", reply_markup=markup)
    elif message.text == "🎂 Изменить возраст":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        row = []
        for age in ages:
            row.append(types.KeyboardButton(str(age)))
            if len(row) == 10:
                markup.row(*row)
                row = []
        if row:
            markup.row(*row)
        bot.send_message(user_id, "Выберите новый возраст:", reply_markup=markup)
    elif message.text == "💖 Изменить интересы":
        markup = types.InlineKeyboardMarkup(row_width=2)
        buttons = [types.InlineKeyboardButton(text=i, callback_data=f"interest_{i}") for i in interests]
        markup.add(*buttons)
        bot.send_message(user_id, "Выберите новые интересы:", reply_markup=markup)
    elif message.text == "🔙 Назад":
        bot.send_message(user_id, "Вы в главном меню:", reply_markup=main_menu_markup())

# ===== Команда /stop =====
@bot.message_handler(commands=['stop'])
def stop_command(message):
    stop_chat(message.from_user.id)

# ===== Завершение чата =====
def stop_chat(user_id):
    if user_id in active_chats:
        partner_id = active_chats.pop(user_id)
        active_chats.pop(partner_id, None)
        remove_markup = types.ReplyKeyboardRemove()
        bot.send_message(user_id, "✅ Диалог завершён", reply_markup=remove_markup)
        bot.send_message(partner_id, "✅ Диалог завершён", reply_markup=remove_markup)
        bot.send_message(user_id, "Вы в главном меню:", reply_markup=main_menu_markup())
        bot.send_message(partner_id, "Вы в главном меню:", reply_markup=main_menu_markup())
        bot.send_message(ADMIN_ID, f"Диалог между {user_id} и {partner_id} завершен")
    else:
        bot.send_message(user_id, "❌ Вы не находитесь в чате", reply_markup=main_menu_markup())

bot.polling()
