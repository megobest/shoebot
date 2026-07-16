import logging
import time
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

# 1. መረጃዎችህን እዚህ አስገባ
BOT_TOKEN = "8994613743:AAFZlyV6F_qJQkbt68Ahm1nWtdOX1a3rcE0" 
OWNER_CHAT_ID = 5997262731  # የአንተ የቴሌግራም ID

CHOOSING_SHOE, GETTING_NAME, GETTING_PHONE, GETTING_SIZE, GETTING_LOCATION = range(5)

SHOES_DATABASE = {
    "👟 ስኒከር (Sneakers)": [
        {"name": "Nike Air Force 1", "price": "3500 Birr", "size": "40-44", "photo": "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=500"},
        {"name": "Adidas Samba", "price": "2800 Birr", "size": "39-43", "photo": "https://images.unsplash.com/photo-1491553895911-0055eca6402d?w=500"}
    ],
    "👞 የወንዶች ክላሲክ": [
        {"name": "Leather Oxford", "price": "4000 Birr", "size": "40-45", "photo": "https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=500"}
    ],
    "👠 የሴቶች ጫማ": [
        {"name": "Heels Red", "price": "3200 Birr", "size": "36-40", "photo": "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=500"}
    ]
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_keyboard = [
        ["👟 የጫማ ዓይነቶች", "🔥 ቅናሾች"],
        ["📞 አድራሻ እና ማዘዣ"]
    ]
    markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)
    await update.message.reply_text(
        "እንኳን ወደ ጫማ ቤታችን በሰላም መጡ! የሚፈልጉትን መርጠው ማዘዝ ይችላሉ።",
        reply_markup=markup
    )

async def show_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_keyboard = [
        ["👟 ስኒከር (Sneakers)", "👞 የወንዶች ክላሲክ"],
        ["👠 የሴቶች ጫማ", "🔙 ወደ ዋናው ማውጫ"]
    ]
    markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)
    await update.message.reply_text("እባክዎ መመልከት የሚፈልጉትን ምድብ ይምረጡ፦", reply_markup=markup)

async def show_shoes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category = update.message.text
    if category in SHOES_DATABASE:
        for shoe in SHOES_DATABASE[category]:
            caption = f"👟 **{shoe['name']}**\n💰 ዋጋ: {shoe['price']}\n📏 ያሉ ሳይዞች: {shoe['size']}\n\nለማዘዝ /order የሚለውን ይጫኑ!"
            try:
                await update.message.reply_photo(photo=shoe['photo'], caption=caption, parse_mode="Markdown")
            except Exception:
                await update.message.reply_text(caption, parse_mode="Markdown")
    elif category == "🔙 ወደ ዋናው ማውጫ":
        await start(update, context)

async def start_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("በመጀመሪያ **ሙሉ ስምዎን** ይጻፉልን? (ለማቋረጥ /cancel ይበሉ)")
    return GETTING_NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['name'] = update.message.text
    await update.message.reply_text("የሚፈልጉትን የጫማ ስም እና ሳይዝ (Size) ይጻፉ?")
    return GETTING_SIZE

async def get_size(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['shoe_details'] = update.message.text
    await update.message.reply_text("እርስዎን የምናገኝበት **ስልክ ቁጥር** ያስገቡ?")
    return GETTING_PHONE

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['phone'] = update.message.text
    await update.message.reply_text("ዕቃው የሚደርስበትን **አድራሻ (ቦታ)** ይጻፉልን?")
    return GETTING_LOCATION

async def get_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['location'] = update.message.text
    name = context.user_data['name']
    shoe_details = context.user_data['shoe_details']
    phone = context.user_data['phone']
    location = context.user_data['location']
    username = f"@{update.effective_user.username}" if update.effective_user.username else "የለውም"
    
    summary = (
        f"🚨 **አዲስ ትዕዛዝ ደርሷል!** 🚨\n\n"
        f"👤 ስም: {name}\n"
        f"📞 ስልክ: {phone}\n"
        f"👟 የጫማ ምርጫ: {shoe_details}\n"
        f"📍 አድራሻ: {location}\n"
        f"💬 ቴሌግራም: {username}"
    )
    await context.bot.send_message(chat_id=OWNER_CHAT_ID, text=summary, parse_mode="Markdown")
    await update.message.reply_text("እናመሰግናለን! ትዕዛዝዎ በተሳካ ሁኔታ ተመዝግቧል። የሱቃችን ባለቤት በቅርቡ በስልክ ያገኝዎታል።")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ትዕዛዙ ተቋርጧል። ወደ ዋናው ማውጫ ለመመለስ /start ይበሉ።")
    return ConversationHandler.END

def main():
    while True:
        try:
            app = Application.builder().token(BOT_TOKEN).build()
            
            order_conv = ConversationHandler(
                entry_points=[CommandHandler("order", start_order), MessageHandler(filters.Text("📞 አድራሻ እና ማዘዣ"), start_order)],
                states={
                    GETTING_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
                    GETTING_SIZE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_size)],
                    GETTING_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
                    GETTING_LOCATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_location)],
                },
                fallbacks=[CommandHandler("cancel", cancel)]
            )
            
            app.add_handler(CommandHandler("start", start))
            app.add_handler(MessageHandler(filters.Text("👟 የጫማ ዓይነቶች"), show_categories))
            app.add_handler(MessageHandler(filters.Text(list(SHOES_DATABASE.keys()) + ["🔙 ወደ ዋናው ማውጫ"]), show_shoes))
            app.add_handler(order_conv)
            
            print("ቦቱ ሥራ ጀምሯል...")
            app.run_polling()
            
        except Exception as e:
            print(f"ኔትወርክ ተቋርጧል ወይም ስህተት ተፈጥሯል: {e}")
            print("ከ 5 ሰከንድ በኋላ በራሱ እንደገና ይነሳል...")
            time.sleep(5)

if __name__ == "__main__":
    main()