# bot.py
# Python-Telegram-Bot v20+ (async) uchun
import os
import csv
import io
from datetime import date, timedelta
from functools import wraps

import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ----------------------------
# .env yuklash
# ----------------------------
load_dotenv()

# Telegram & Backend sozlamalari
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/")
DRF_TOKEN = os.getenv("DRF_TOKEN")  # Django REST TokenAuth: `Token <token>`

# Adminlar (vergul bilan ajratilgan ID lar) masalan: ADMIN_USER_IDS=123,456
_admin_env = os.getenv("ADMIN_USER_IDS", "")
try:
    ADMIN_USER_IDS = [int(x.strip()) for x in _admin_env.split(",") if x.strip()]
except Exception:
    ADMIN_USER_IDS = []

if not TELEGRAM_TOKEN:
    raise RuntimeError("TELEGRAM_TOKEN topilmadi. .env ga qo‘ying.")

# requests.Session — DRF TokenAuth bilan
session = requests.Session()
session.headers.update({"Accept": "application/json"})
if DRF_TOKEN:
    session.headers.update({"Authorization": f"Token {DRF_TOKEN}"})


# ----------------------------
# Suhbat (Conversation) holatlari
# ----------------------------
GET_TAG_NUMBER, GET_BREED, GET_BIRTH_DATE, GET_GENDER = range(4)

# ----------------------------
# Oddiy i18n (chat bo‘yicha RAM da)
# ----------------------------
LANG = {}  # chat_id -> "uz" | "ru"

def t(chat_id, uz, ru):
    lang = LANG.get(chat_id, "uz")
    return uz if lang == "uz" else ru

# ----------------------------
# Admin-only dekorator
# ----------------------------
def admin_only(func):
    @wraps(func)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id if update.effective_user else None
        if user_id not in ADMIN_USER_IDS:
            await update.message.reply_text("Kechirasiz, bu buyruq faqat administratorlar uchun.")
            return
        return await func(update, context, *args, **kwargs)
    return wrapped

# ----------------------------
# /start va /help
# ----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    msg = t(
        chat_id,
        "Assalomu alaykum! Men ferma botiman.\n\n"
        "<b>Buyruqlar:</b>\n"
        "• /list_animals — Ro‘yxat\n"
        "• /get <code>birka</code> — Hayvon pasporti\n"
        "• /add — (Admin) Yangi hayvon qo‘shish (dialog)\n"
        "• /delete <code>birka</code> — (Admin) O‘chirish\n"
        "• /stats — Ferma statistikasi\n"
        "• /export_animals — Hayvonlarni CSV ko‘rinishida yuborish\n"
        "• /set_lang uz|ru — Tilni almashtirish",
        "Здравствуйте! Я ферма-бот.\n\n"
        "<b>Команды:</b>\n"
        "• /list_animals — Список\n"
        "• /get <code>бирка</code> — Паспорт животного\n"
        "• /add — (Админ) Добавить животное (диалог)\n"
        "• /delete <code>бирка</code> — (Админ) Удалить\n"
        "• /stats — Статистика фермы\n"
        "• /export_animals — CSV со списком животных\n"
        "• /set_lang uz|ru — Смена языка",
    )
    await update.message.reply_html(msg, disable_web_page_preview=True)

help_cmd = start  # /help alias

# ----------------------------
# /set_lang uz|ru
# ----------------------------
async def set_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    args = context.args
    if not args or args[0].lower() not in ("uz", "ru"):
        await update.message.reply_text("Foydalanish: /set_lang uz | ru")
        return
    LANG[chat_id] = args[0].lower()
    msg = t(chat_id, "✅ Til o‘rnatildi.", "✅ Язык установлен.")
    await update.message.reply_text(msg)

# ----------------------------
# /list_animals
# ----------------------------
async def list_animals(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    try:
        r = session.get(f"{API_BASE_URL}animals/", timeout=15)
        if r.status_code == 401:
            await update.message.reply_text(t(chat_id, "🔒 Backend: 401 (auth kerak).", "🔒 Бэкенд: 401 (нужна авторизация)."))
            return
        r.raise_for_status()
        animals = r.json()
        if not animals:
            await update.message.reply_text(t(chat_id, "Hozircha hayvonlar yo‘q.", "Пока нет животных."))
            return

        msg = t(chat_id, "Fermadagi hayvonlar ro‘yxati:\n\n", "Список животных на ферме:\n\n")
        for a in animals[:10]:
            msg += (
                f"🆔 <b>Birka:</b> {a.get('tag_number', 'N/A')}\n"
                f"🐄 <b>Zoti:</b> {a.get('breed', 'N/A')}\n"
                "--------------------\n"
            )
        await update.message.reply_html(msg)
    except Exception:
        await update.message.reply_text(t(chat_id, "Xatolik: serverga ulanib bo‘lmadi.", "Ошибка: не удалось подключиться к серверу."))

# ----------------------------
# /get <birka> — Pasport
# ----------------------------
async def get_animal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    args = context.args
    if not args:
        await update.message.reply_html(
            t(chat_id, "Iltimos, birka kiriting: /get <code>2312</code>", "Укажите бирку: /get <code>2312</code>")
        )
        return

    tag_number = args[0]
    try:
        animal_res = session.get(f"{API_BASE_URL}animals/{tag_number}/", timeout=15)
        if animal_res.status_code == 404:
            await update.message.reply_text(t(chat_id, f"'{tag_number}' topilmadi.", f"'{tag_number}' не найдено."))
            return
        animal_res.raise_for_status()
        animal = animal_res.json()
        animal_id = animal.get('id')

        msg = f"📄 <b>{t(chat_id, 'Hayvon Pasporti', 'Паспорт животного')}: {animal.get('tag_number')}</b>\n\n"
        msg += f"<b>{t(chat_id, 'Asosiy Ma’lumotlar', 'Основные данные')}:</b>\n"
        msg += f"  - <b>{t(chat_id, 'Laqabi', 'Кличка')}:</b> {animal.get('name') or t(chat_id, 'Kiritilmagan', 'Не указано')}\n"
        msg += f"  - <b>{t(chat_id, 'Zoti', 'Порода')}:</b> {animal.get('breed')}\n"
        msg += f"  - <b>{t(chat_id, 'Jinsi', 'Пол')}:</b> {animal.get('gender')}\n"
        msg += f"  - <b>{t(chat_id, 'Tug’ilgan sana', 'Дата рождения')}:</b> {animal.get('birth_date')}\n\n"

        # nasl
        msg += f"<b>{t(chat_id, 'Nasli', 'Родословная')}:</b>\n"
        msg += f"  - <b>{t(chat_id, 'Onasi (birka)', 'Мать (бирка)')}:</b> {animal.get('mother_tag') or t(chat_id, 'Noma’lum', 'Неизвестно')}\n"
        msg += f"  - <b>{t(chat_id, 'Otasi (birka)', 'Отец (бирка)')}:</b> {animal.get('father_tag') or t(chat_id, 'Noma’lum', 'Неизвестно')}\n\n"

        # tibbiy tarix (oxirgi 3)
        try:
            h = session.get(f"{API_BASE_URL}health-records/", params={"animal": animal_id}, timeout=15).json()
        except Exception:
            h = []
        msg += f"<b>{t(chat_id, 'Tibbiy tarixi (oxirgi)', 'Мед.история (последние)')}:</b>\n"
        if not h:
            msg += "  - " + t(chat_id, "Yozuv yo‘q.", "Нет записей.") + "\n\n"
        else:
            for r in h[:3]:
                msg += f"  - {r.get('event_date')}: {r.get('event_type')} — <i>{r.get('description')}</i>\n"
            msg += "\n"

        # agar urg‘ochi bo‘lsa — sut
        if animal.get('gender') == 'urgʻochi':
            try:
                m = session.get(f"{API_BASE_URL}milk-yields/", params={"cow": animal_id}, timeout=15).json()
            except Exception:
                m = []
            msg += f"<b>{t(chat_id, 'Sut sog’imi (oxirgi)', 'Надои молока (последние)')}:</b>\n"
            if not m:
                msg += "  - " + t(chat_id, "Ma’lumot yo‘q.", "Нет данных.") + "\n"
            else:
                for r in m[:3]:
                    msg += f"  - {r.get('yield_date')}: {r.get('amount_liters')} L\n"

        await update.message.reply_html(msg, disable_web_page_preview=True)
    except Exception:
        await update.message.reply_text(t(chat_id, "Xatolik: serverga ulanib bo‘lmadi.", "Ошибка: не удалось подключиться к серверу."))

# ----------------------------
# /delete <birka> (admin)
# ----------------------------
@admin_only
async def delete_animal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    args = context.args
    if not args:
        await update.message.reply_html(t(chat_id, "Foydalanish: /delete <code>birka</code>", "Использование: /delete <code>бирка</code>"))
        return
    tag_number = args[0]
    try:
        r = session.delete(f"{API_BASE_URL}animals/{tag_number}/", timeout=15)
        if r.status_code == 404:
            await update.message.reply_text(t(chat_id, f"'{tag_number}' topilmadi.", f"'{tag_number}' не найдено."))
            return
        if r.status_code == 204:
            await update.message.reply_text(t(chat_id, "✅ O‘chirildi.", "✅ Удалено."))
        else:
            r.raise_for_status()
    except Exception:
        await update.message.reply_text(t(chat_id, "Xatolik: o‘chirishda muammo.", "Ошибка: не удалось удалить."))

# ----------------------------
# /add dialog (admin)
# ----------------------------
@admin_only
async def add_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    chat_id = update.effective_chat.id
    await update.message.reply_html(t(chat_id, "Yangi hayvon qo‘shamiz. <b>Birka</b> kiriting:", "Добавим животное. Введите <b>бирку</b>:"))
    return GET_TAG_NUMBER

async def get_tag_number_conv(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['tag_number'] = (update.message.text or "").strip()
    await update.message.reply_html("Zotini kiriting:")
    return GET_BREED

async def get_breed_conv(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['breed'] = (update.message.text or "").strip()
    await update.message.reply_html("Tug‘ilgan sana (YYYY-MM-DD) kiriting:")
    return GET_BIRTH_DATE

async def get_birth_date_conv(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['birth_date'] = (update.message.text or "").strip()
    await update.message.reply_html("Jinsi (erkak / urgʻochi) kiriting:")
    return GET_GENDER

async def get_gender_and_save(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    chat_id = update.effective_chat.id
    context.user_data['gender'] = (update.message.text or "").strip()
    payload = {
        "tag_number": context.user_data.get("tag_number"),
        "breed": context.user_data.get("breed"),
        "birth_date": context.user_data.get("birth_date"),
        "gender": context.user_data.get("gender"),
        # backend defaultlarga tayanamiz:
        # "status": "buzoq", "entry_type": "tugilgan", "is_active": True, ...
    }
    try:
        r = session.post(f"{API_BASE_URL}animals/", json=payload, timeout=20)
        if r.status_code in (200, 201):
            await update.message.reply_text(t(chat_id, "✅ Muvaffaqiyatli qo‘shildi!", "✅ Успешно добавлено!"))
        else:
            # DRF error detail
            try:
                err = r.json()
            except Exception:
                err = {"detail": r.text}
            await update.message.reply_text(t(chat_id, f"❌ Xatolik: {err}", f"❌ Ошибка: {err}"))
    except Exception:
        await update.message.reply_text(t(chat_id, "❌ Xatolik yuz berdi.", "❌ Произошла ошибка."))
    context.user_data.clear()
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text("Bekor qilindi.")
    return ConversationHandler.END

# ----------------------------
# /stats — KPI
# ----------------------------
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        animals = session.get(f"{API_BASE_URL}animals/", timeout=20).json()
        milk = session.get(f"{API_BASE_URL}milk-yields/", timeout=20).json()
        health = session.get(f"{API_BASE_URL}health-records/", timeout=20).json()

        total_animals = len(animals)
        cows = sum(1 for a in animals if a.get("gender") == "urgʻochi")
        bulls = sum(1 for a in animals if a.get("gender") == "erkak")

        today = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        milk_today = sum(float(m.get("amount_liters", 0) or 0) for m in milk if m.get("yield_date") == today)
        milk_yesterday = sum(float(m.get("amount_liters", 0) or 0) for m in milk if m.get("yield_date") == yesterday)

        last7 = (date.today() - timedelta(days=7)).isoformat()
        last7_health = [h for h in health if (h.get("event_date") or "") >= last7]

        text = (
            "📊 <b>Ferma statistikasi</b>\n\n"
            f"🐮 Jami hayvon: <b>{total_animals}</b>\n"
            f"  ├─ Urgʻochi: <b>{cows}</b>\n"
            f"  └─ Erkak: <b>{bulls}</b>\n\n"
            f"🥛 Bugungi sut: <b>{milk_today:.1f} L</b>\n"
            f"   Kecha: <b>{milk_yesterday:.1f} L</b>\n\n"
            f"🏥 Oxirgi 7 kunda tibbiy yozuvlar: <b>{len(last7_health)}</b> ta\n"
        )
        await update.message.reply_html(text)
    except Exception:
        await update.message.reply_text(t(chat_id, "Xatolik: statistikani hisoblay olmadim.", "Ошибка: не удалось посчитать статистику."))

# ----------------------------
# /export_animals — CSV
# ----------------------------
async def export_animals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        animals = session.get(f"{API_BASE_URL}animals/", timeout=30).json()
        if not animals:
            await update.message.reply_text(t(chat_id, "Eksport qilinadigan hayvon yo‘q.", "Нет данных для экспорта."))
            return

        fields = ["tag_number", "name", "breed", "gender", "birth_date", "status", "entry_type"]
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=fields)
        writer.writeheader()
        for a in animals:
            row = {k: a.get(k, "") for k in fields}
            writer.writerow(row)

        byte_buf = io.BytesIO(buf.getvalue().encode("utf-8-sig"))
        byte_buf.name = "animals_export.csv"
        byte_buf.seek(0)
        await update.message.reply_document(document=byte_buf, caption="📦 Hayvonlar CSV eksporti")
    except Exception:
        await update.message.reply_text(t(chat_id, "Xatolik: CSV eksport muvaffaqiyatsiz.", "Ошибка: не удалось сформировать CSV."))

# ----------------------------
# main()
# ----------------------------
def main() -> None:
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # /add suhbati
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("add", add_start)],
        states={
            GET_TAG_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_tag_number_conv)],
            GET_BREED: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_breed_conv)],
            GET_BIRTH_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_birth_date_conv)],
            GET_GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_gender_and_save)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    application.add_handler(conv_handler)

    # Oddiy komandalar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(CommandHandler("set_lang", set_lang))
    application.add_handler(CommandHandler("list_animals", list_animals))
    application.add_handler(CommandHandler("get", get_animal))
    application.add_handler(CommandHandler("delete", delete_animal))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("export_animals", export_animals))

    print("Bot ishga tushdi...")
    application.run_polling(allowed_updates=["message", "edited_message"])

if __name__ == "__main__":
    main()
