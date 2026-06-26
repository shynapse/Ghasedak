import logging
import asyncio
from flask import Flask, request
from db import init_db, get_subscriber, upsert_subscriber, set_enabled, set_waiting_for_hour
from config import TOKEN
import os

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ChatMember,
    ChatMemberUpdated)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ChatMemberHandler,
    ContextTypes,
    filters)

# ======================
# Logging
# ======================
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("logs/bot.log", encoding="utf-8"),
        logging.StreamHandler()])
logger = logging.getLogger(__name__)

# ======================
# Keyboard
# ======================

keyboard = [
    [
        InlineKeyboardButton("افزودن به گروه 👥", url="https://t.me/GhasedakPoemBot?startgroup=true"),
        InlineKeyboardButton("زمان‌بندی شعر ⏰", callback_data="set_time")],
    [InlineKeyboardButton("دیگه نفرست ❌", callback_data="unsubscribe")],
    [InlineKeyboardButton("پشیمون شدم 🙂‍↔", callback_data="resubscribe")],
    [InlineKeyboardButton("چطور کار میکنه 📖", callback_data="help")],]
reply_markup = InlineKeyboardMarkup(keyboard)

# ======================
# Handlers
# ======================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    sub = get_subscriber(str(user.id))
    hour = sub["hour"] if sub else 7
    upsert_subscriber(chat_id=str(user.id), first_name=user.first_name, enabled=True, hour=hour)
    logger.info(f"User {user.first_name} : {user.id} started the bot (hour={hour})")
    if update.effective_chat.type == "private":
        text = (
            "سلام رفیق 🌸\n\n"
            "به قاصدک خوش آمدی.\n"
            "پیام‌آور شعر فارسی برای لحظه‌هایی که دلت هوای شعر میکنه.\n"
            "یکی از گزینه‌های زیر را انتخاب کن و همراه قاصدک شو.✨")
    else:
        text = "قاصدک فعال شد 🎉\nبرای شروع /start رو لمس کن. 🌸"
    await update.message.reply_text(text, reply_markup=reply_markup)


async def unsubscribe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    user = update.effective_user
    set_enabled(chat_id, False)
    logger.info(f"User {user.first_name} : {chat_id} unsubscribed")
    await update.message.reply_text(
        "«شما را به خیر و مارا به سلامت \n"
        "چه کنم که دارم زین کار شکایت» \n\n"
        f"دلمون برات تنگ میشه {user.first_name} عزیز. 💔",
        reply_markup=reply_markup,)


async def settime_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    chat_id = str(update.effective_chat.id)
    sub = get_subscriber(chat_id)
    if not sub:
        upsert_subscriber(chat_id, first_name=user.first_name, enabled=True, hour=7)
    set_waiting_for_hour(chat_id, True)
    await update.message.reply_text(
        "لطفا ساعت دلخواهت برای دریافت شعر رو وارد کن.\n"
        "(فقط یک عدد بین 0 تا 23)")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    chat_id = str(update.effective_chat.id)
    sub = get_subscriber(chat_id)

    # Check waiting state from database instead of context.user_data
    if not sub or not sub.get("waiting_for_hour"):
        return

    try:
        hour = int(update.message.text.strip())
        if not (0 <= hour <= 23):
            await update.message.reply_text("این عدد درست نیست 🤨\nیک عدد بین 0 تا 23 وارد کن!")
            return
        upsert_subscriber(chat_id, first_name=user.first_name, enabled=True, hour=hour)
        set_waiting_for_hour(chat_id, False)
        logger.info(f"User {user.first_name} : set hour to {hour}")
        await update.message.reply_text(
            f"از این به بعد شعرها سر ساعت {hour} برات ارسال میشن. ✅",
            reply_markup=reply_markup,)
    except ValueError:
        await update.message.reply_text("لطفا فقط عدد وارد کن\n(مثلا 6 یا 19)")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    chat_id = str(query.message.chat.id)
    user = update.effective_user
    data = query.data

    if data == "set_time":
        sub = get_subscriber(chat_id)
        if not sub:
            upsert_subscriber(chat_id, first_name=user.first_name, enabled=True, hour=7)
        set_waiting_for_hour(chat_id, True)
        await query.message.reply_text(
            "لطفا ساعت دلخواهت برای دریافت شعر رو وارد کن.\n(فقط یک عدد بین 0 تا 23)")

    elif data == "unsubscribe":
        sub = get_subscriber(chat_id)
        if sub and sub["enabled"] == False:
            await query.message.reply_text("شما همین الان هم مشترک نیستید! 🌸")
            return
        set_enabled(chat_id, False)
        logger.info(f"User {user.first_name} : {chat_id} unsubscribed via button")
        await query.message.reply_text(
            "«شما را به خیر و مارا به سلامت \n"
            "چه کنم که دارم زین کار شکایت» \n\n"
            f"دلمون برات تنگ میشه {user.first_name} عزیز. 💔",
            reply_markup=reply_markup)

    elif data == "resubscribe":
        sub = get_subscriber(chat_id)
        if sub and sub["enabled"] == True:
            await query.message.reply_text("شما همین الان هم مشترک هستید! 🌸")
            return
        set_enabled(chat_id, True)
        hour = sub["hour"] if sub else 7
        logger.info(f"User {user.first_name} : {chat_id} resubscribed (hour={hour})")
        await query.message.reply_text(
            "«سلام و صد سلام ای یار قدیمی\n"
            "دنیا بی وفاترین و تو باوفا ترینی»\n\n"
            f"خوش برگشتی {user.first_name} عزیز. ❤️\n"
            f"از این به بعد ساعت {hour} برات شعر میفرستم.",
            reply_markup=reply_markup)

    elif data == "help":
        text = (
            "🌸 •  به قاصدک خوش آمدید\n\n"
            "• قاصدک، پیام‌آور شعر و ادب فارسی است. جایی برای آن‌هایی که دوست دارند در میان شلوغی روزمره، چند لحظه را با شعر سپری کنند و از زیبایی کلمات لذت ببرند.\n\n"
            "• در قاصدک، شعر همیشه در دسترس شماست :\n\n"
            "📖 •‌ دریافت شعر در هر زمان هر وقت خواستید، قاصدک شعری تازه برایتان می‌آورد. فرقی نمی‌کند آغاز روز باشد یا نیمه‌شب کافی است از قاصدک بخواهید تا بیتی یا قطعه‌ای از گنجینه شاعران فارسی برایتان بخواند.\n\n"
            "•‌ اگر دوست دارید شعرها به صورت خودکار برایتان ارسال شوند، می‌توانید زمان مورد نظر خود را انتخاب کنید تا شعر درست در ساعتی که می‌پسندید به دستتان برسد.\n\n"
            "👥 • بعضی شعرها زمانی زیباتر می‌شوند که با دیگران خوانده شوند. قاصدک را به گروه‌های خود اضافه کنید تا لذت شعر در میان اعضای گروه نیز تقسیم شود.\n\n"
            "همراهی با شعر فارسی اشعار انتخاب‌شده از میان آثار شاعران بزرگ فارسی برگزیده می‌شوند تا هر بار تجربه‌ای دلنشین و ارزشمند برای شما رقم بخورد.\n\n"
            "ساده، آرام و دوست‌داشتنی. قاصدک تلاش می‌کند بدون پیچیدگی و شلوغی، شعر را به بخشی از گفتگوها و لحظه‌های روزانه شما تبدیل کند.\n\n"
            "❤️ • امیدواریم هر پیامی که از قاصدک دریافت می‌کنید، لبخندی بر لبانتان بنشاند و یادآور زیبایی زبان و ادبیات فارسی باشد.\n\n"
            "قاصدک، همراهی کوچک برای دوستداران شعر و ادب فارسی.\n\n")
        await query.message.reply_text(text)


def _extract_membership_change(chat_member_update: ChatMemberUpdated):
    diff = chat_member_update.difference()
    status_change = diff.get("status")
    if status_change is None:
        return None
    old_status, new_status = status_change
    old_is_member, new_is_member = diff.get("is_member", (None, None))
    member_statuses = (ChatMember.MEMBER, ChatMember.ADMINISTRATOR, ChatMember.OWNER)
    was_member = old_status in member_statuses or (
        old_status == ChatMember.RESTRICTED and old_is_member is True)
    is_member = new_status in member_statuses or (
        new_status == ChatMember.RESTRICTED and new_is_member is True)
    return was_member, is_member


async def track_chats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    result = _extract_membership_change(update.my_chat_member)
    if result is None:
        return
    was_member, is_member = result
    chat = update.effective_chat
    chat_id = str(chat.id)
    if not was_member and is_member:
        sub = get_subscriber(chat_id)
        if sub:
            set_enabled(chat_id, True)
        else:
            upsert_subscriber(chat_id, first_name=chat.title or "", enabled=True, hour=7)
        logger.info(f"Bot added to chat {chat_id} ({chat.title or chat.type})")
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text=(
                    "سلام رفیق 🌸\n\n"
                    "به قاصدک خوش آمدی.\n"
                    "پیام‌آور شعر فارسی برای لحظه‌هایی که دلت هوای شعر میکنه.\n"
                    "یکی از گزینه‌های زیر را انتخاب کن و همراه قاصدک شو.✨"))

        except Exception as e:
            logger.error(f"Failed to send welcome message to {chat_id}: {e}")
    elif was_member and not is_member:
        set_enabled(chat_id, False)
        logger.info(f"Bot removed from chat {chat_id}")


# ======================
# App Setup — cPanel/Passenger compatible
# ======================

init_db()
logger.info("Database initialized successfully.")


def build_app() -> Application:
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe_cmd))
    app.add_handler(CommandHandler("settime", settime_cmd))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(ChatMemberHandler(track_chats, ChatMemberHandler.MY_CHAT_MEMBER))
    return app


async def process_update(data: dict) -> None:
    app = build_app()
    await app.initialize()
    await app.start()
    try:
        update = Update.de_json(data, app.bot)
        await app.process_update(update)
    finally:
        await app.stop()
        await app.shutdown()


# ======================
# Flask
# ======================

flask_app = Flask(__name__)

@flask_app.route("/")
def home():
    return "Ghasedak Bot Running", 200

@flask_app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = request.get_json(force=True)
        logger.info(f"Webhook received update: {data.get('update_id')}")
        asyncio.run(process_update(data))
        return "OK", 200
    except Exception:
        logger.exception("Webhook Error")
        return "ERROR", 500


# cPanel Passenger entry point
application = flask_app
