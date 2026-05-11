import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ConversationHandler, ContextTypes, filters
)

TOKEN = "8504444165:AAFJG46TBHx2x7QlMrsodoSWcOQM1WGrZsA"
ADMIN_ID = 7356102044

(TOVAR_NOMI, TOVAR_NARX, TOVAR_TAVSIF, TOVAR_RASM,
 TOVAR_KATEGORIYA, QIDIRISH) = range(6)

tovarlar = {}
tovar_counter = 0

KATEGORIYALAR = ["Elektronika", "Kiyim", "Uy jihozlari", "Avtomobil", "Kitoblar", "Boshqa"]

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("Tovar qoshish", callback_data="tovar_qosh")],
        [InlineKeyboardButton("Tovar qidirish", callback_data="qidirish")],
        [InlineKeyboardButton("Barcha tovarlar", callback_data="barchasi")],
        [InlineKeyboardButton("Kategoriya boyicha", callback_data="kategoriya")],
        [InlineKeyboardButton("Mening tovarlarim", callback_data="mening_tovarlarim")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"Salom, {user.first_name}!\n\nUzMarket Botga xush kelibsiz!\n\nNima qilmoqchisiz?",
        reply_markup=reply_markup
    )


async def tovar_qosh_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("Tovar nomini kiriting:")
    return TOVAR_NOMI


async def tovar_nomi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['nomi'] = update.message.text
    await update.message.reply_text("Narxini kiriting (somda):")
    return TOVAR_NARX


async def tovar_narx(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['narx'] = update.message.text
    await update.message.reply_text("Tavsif kiriting:")
    return TOVAR_TAVSIF


async def tovar_tavsif(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['tavsif'] = update.message.text
    await update.message.reply_text("Tovar rasmini yuboring:")
    return TOVAR_RASM


async def tovar_rasm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.photo:
        context.user_data['rasm'] = update.message.photo[-1].file_id
    else:
        context.user_data['rasm'] = None
    keyboard = [[InlineKeyboardButton(k, callback_data="kat_" + k)] for k in KATEGORIYALAR]
    await update.message.reply_text("Kategoriyani tanlang:", reply_markup=InlineKeyboardMarkup(keyboard))
    return TOVAR_KATEGORIYA


async def tovar_kategoriya(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global tovar_counter
    query = update.callback_query
    await query.answer()
    kategoriya = query.data.replace("kat_", "")
    context.user_data['kategoriya'] = kategoriya
    tovar_counter += 1
    tid = tovar_counter
    user = query.from_user
    tovarlar[tid] = {
        "id": tid,
        "nomi": context.user_data['nomi'],
        "narx": context.user_data['narx'],
        "tavsif": context.user_data['tavsif'],
        "rasm": context.user_data['rasm'],
        "kategoriya": kategoriya,
        "sotuvchi_id": user.id,
        "sotuvchi_username": user.username if user.username else user.first_name
    }
    await query.message.reply_text("Tovar qoshildi!\n\n" + context.user_data['nomi'] + "\nNarx: " + context.user_data['narx'] + " som")
    return ConversationHandler.END


async def barchasi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not tovarlar:
        await query.message.reply_text("Hozircha tovarlar yoq.")
        return
    for tid, t in tovarlar.items():
        matn = t['nomi'] + "\nNarx: " + t['narx'] + " som\n" + t['tavsif'] + "\nSotuvchi: " + t['sotuvchi_username']
        keyboard = [[InlineKeyboardButton("Boglanish", url="https://t.me/" + t['sotuvchi_username'])]]
        if t['rasm']:
            await query.message.reply_photo(t['rasm'], caption=matn, reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await query.message.reply_text(matn, reply_markup=InlineKeyboardMarkup(keyboard))


async def qidirish_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("Qidiruv sozini kiriting:")
    return QID
