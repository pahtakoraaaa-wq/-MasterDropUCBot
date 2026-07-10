import telebot
from telebot import types
import json
from datetime import datetime

# Bot tokeni
BOT_TOKEN = "8837725711:AAG0ooLBRFgkSLNhgUHCeNMFxgDf7ymXR98"
CHANNEL_ID = "@MasterDropUC"
ADMIN_ID = 7834318949

# UC narxlari
UC_PRICES = {
    60: 11000,
    120: 22000,
    180: 33000,
    325: 55000,
    385: 65000,
    445: 75000,
    660: 110000,
    720: 120000,
    810: 135000,
    990: 165000,
    1320: 220000,
    1800: 275000,
    3850: 550000
}

bot = telebot.TeleBot(BOT_TOKEN)

# Buyurtmalar saqlash uchun
orders = {}

# ============== START BUYRUG'I ==============
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("💎 UC Narxlari")
    btn2 = types.KeyboardButton("🛒 Buyurtma")
    btn3 = types.KeyboardButton("📊 Admin Paneli")
    markup.add(btn1, btn2)
    markup.add(btn3)
    
    text = """
🎮 **PUBG UC BOT-GA XUSH KELIBSIZ!** 🎮

⚡️ ID orqali UC tushiramiz
💎 Eng qulay narxlar
🛒 Tez buyurtma qabul qilish

Pastdagi tugmalardan foydalaning:
"""
    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=markup)

# ============== UC NARXLARI ==============
@bot.message_handler(func=lambda message: message.text == "💎 UC Narxlari")
def show_prices(message):
    text = "💎 **PUBG UC NARXLARI** ⚡️\n\n"
    for uc, price in UC_PRICES.items():
        text += f"🔹 {uc} UC — {price:,} so'm\n"
    
    text += "\n⚡️ **ID orqali UC tushiramiz**\n"
    text += "🛒 **Buyurtma:** `/buyurtma`"
    
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

# ============== BUYURTMA ==============
@bot.message_handler(func=lambda message: message.text == "🛒 Buyurtma" or message.text == "/buyurtma")
def order_start(message):
    msg = bot.send_message(message.chat.id, "🎮 **PUBG ID-ni yozing:**", parse_mode="Markdown")
    bot.register_next_step_handler(msg, process_pubg_id)

def process_pubg_id(message):
    if message.text.isdigit():
        pubg_id = message.text
        orders[message.chat.id] = {'pubg_id': pubg_id}
        
        # UC tanlash
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        for i, uc in enumerate(list(UC_PRICES.keys())):
            if i % 2 == 0:
                row = [types.KeyboardButton(f"{uc} UC")]
            if i % 2 == 1:
                row.append(types.KeyboardButton(f"{uc} UC"))
                markup.add(*row)
        
        # Oxirgi tugma
        if len(UC_PRICES) % 2 == 1:
            markup.add(types.KeyboardButton(f"{list(UC_PRICES.keys())[-1]} UC"))
        
        msg = bot.send_message(message.chat.id, "💎 **UC miqdorini tanlang:**", parse_mode="Markdown", reply_markup=markup)
        bot.register_next_step_handler(msg, process_uc_amount)
    else:
        msg = bot.send_message(message.chat.id, "❌ **Xato! Faqat raqam yozing!**", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_pubg_id)

def process_uc_amount(message):
    chat_id = message.chat.id
    text = message.text.split()[0]
    
    if text.isdigit() and int(text) in UC_PRICES:
        uc = int(text)
        orders[chat_id]['uc'] = uc
        orders[chat_id]['price'] = UC_PRICES[uc]
        
        msg = bot.send_message(
            chat_id, 
            "💳 **To'lov usulini tanlang:**\n\n1️⃣ Payme\n2️⃣ Click\n3️⃣ Uzcard", 
            parse_mode="Markdown"
        )
        bot.register_next_step_handler(msg, process_payment_method)
    else:
        msg = bot.send_message(chat_id, "❌ **Xato! UC miqdorini tanlang!**", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_uc_amount)

def process_payment_method(message):
    chat_id = message.chat.id
    payment = message.text
    
    if payment in ["Payme", "Click", "Uzcard", "1", "2", "3"]:
        orders[chat_id]['payment'] = payment
        
        # Buyurtma xulasasi
        order = orders[chat_id]
        summary = f"""
📋 **BUYURTMA XULASASI**

🎮 PUBG ID: `{order['pubg_id']}`
💎 UC: {order['uc']}
💰 Narx: {order['price']:,} so'm
💳 To'lov: {order['payment']}

✅ **To'lov qilgan bo'lsangiz, CONFIRM tugmasini bosing!**
"""
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("✅ CONFIRM"))
        markup.add(types.KeyboardButton("❌ CANCEL"))
        
        msg = bot.send_message(chat_id, summary, parse_mode="Markdown", reply_markup=markup)
        bot.register_next_step_handler(msg, process_confirmation)
    else:
        msg = bot.send_message(chat_id, "❌ **Xato! To'lov usulini tanlang!**", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_payment_method)

def process_confirmation(message):
    chat_id = message.chat.id
    
    if message.text == "✅ CONFIRM":
        order = orders[chat_id]
        
        # Kanal-ga yuborish
        channel_text = f"""
🆕 **YANGI BUYURTMA!**

👤 Foydalanuvchi: @{message.from_user.username if message.from_user.username else message.from_user.first_name}
🎮 PUBG ID: `{order['pubg_id']}`
💎 UC: {order['uc']}
💰 Narx: {order['price']:,} so'm
💳 To'lov: {order['payment']}
⏰ Vaqti: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
"""
        
        try:
            bot.send_message(CHANNEL_ID, channel_text, parse_mode="Markdown")
            
            # Foydalanuvchiga javob
            bot.send_message(
                chat_id, 
                "✅ **Buyurtmangiz qabul qilindi!**\n\n"
                f"Tez orada UC tushiriladi.\n\n"
                f"PUBG ID: `{order['pubg_id']}`",
                parse_mode="Markdown"
            )
            
            del orders[chat_id]
        except Exception as e:
            bot.send_message(chat_id, f"❌ **Xato: {str(e)}**", parse_mode="Markdown")
    
    elif message.text == "❌ CANCEL":
        bot.send_message(chat_id, "❌ **Buyurtma bekor qilindi!**", parse_mode="Markdown")
        if chat_id in orders:
            del orders[chat_id]
    else:
        msg = bot.send_message(chat_id, "❌ **CONFIRM yoki CANCEL tugmasini bosing!**", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_confirmation)

# ============== ADMIN PANELI ==============
@bot.message_handler(func=lambda message: message.text == "📊 Admin Paneli")
def admin_panel(message):
    if message.chat.id == ADMIN_ID:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton("📈 Statistika")
        btn2 = types.KeyboardButton("💬 Xabar yuborish")
        btn3 = types.KeyboardButton("⚙️ Narxlarni o'zgartirish")
        btn4 = types.KeyboardButton("🔙 Orqaga")
        markup.add(btn1, btn2)
        markup.add(btn3, btn4)
        
        bot.send_message(message.chat.id, "📊 **ADMIN PANELI**", parse_mode="Markdown", reply_markup=markup)
    else:
        bot.send_message(message.chat.id, "❌ **Siz admin emassiz!**", parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "📈 Statistika" and message.chat.id == ADMIN_ID)
def statistics(message):
    total_orders = len(orders)
    bot.send_message(
        message.chat.id,
        f"📊 **STATISTIKA**\n\n"
        f"📦 Jami buyurtmalar: {total_orders}",
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda message: message.text == "🔙 Orqaga")
def go_back(message):
    start(message)

# ============== XATOLIKLAR ==============
@bot.message_handler(func=lambda message: True)
def unknown_command(message):
    bot.send_message(message.chat.id, "❌ **Noma'lum buyruq! Tugmalardan foydalaning!**", parse_mode="Markdown")

# ============== BOT ISHGA TUSHURISHISH ==============
if __name__ == "__main__":
    print("🤖 Bot ishga tushdi! Polling boshlandi...")
    bot.infinity_polling()
