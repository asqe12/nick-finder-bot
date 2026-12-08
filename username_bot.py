import os, re, random, logging, requests
from telegram import Update, BotCommand
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
}
S = requests.Session()
S.headers.update(HEADERS)

def _get(url, **kw):
    try:
        return S.get(url, timeout=12, allow_redirects=True, **kw)
    except Exception as e:
        logging.warning("request failed %s: %s", url, e)
        return None

def check_telegram(u):
    r = _get(f"https://t.me/{u}")
    if r is None: return None
    if r.status_code != 200: return False
    h = r.text
    if "If you have Telegram" in h or "tgme_page_icon" not in h: return False
    return True

def check_404(url):
    r = _get(url)
    if r is None: return None
    return r.status_code == 404

def check_nick(username):
    u = username.lstrip("@").strip().lower()
    if not re.fullmatch(r"[a-z0-9_.\-]{3,30}", u):
        return None
    return [
        ("Telegram",    check_telegram(u)),
        ("Instagram",   check_404(f"https://www.instagram.com/{u}/")),
        ("TikTok",      check_404(f"https://www.tiktok.com/@{u}")),
        ("X (Twitter)", check_404(f"https://x.com/{u}")),
        ("YouTube",     check_404(f"https://www.youtube.com/@{u}")),
        ("Reddit",      check_404(f"https://www.reddit.com/user/{u}/about.json")),
        ("ВКонтакте",   check_404(f"https://vk.com/{u}")),
    ]

def icon(v):
    return "🟢 свободно" if v is True else ("🔴 занят" if v is False else "⚪️ не удалось проверить")

SUFFIXES = ["_hd", ".ru", "01", "07", "_official", "real", "live", "pro", "one", "777"]
WORDS = ["mira", "wave", "nova", "echo", "vibe", "zen", "pixel", "cloud", "storm", "flux"]

async def cmd_check(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text("Пример: /check mira")
        return
    for raw in ctx.args[:10]:
        res = check_nick(raw)
        if res is None:
            await update.message.reply_text(f"❌ `{raw}` — некорректный ник (3–30 символов: a-z, 0-9, _ . -)")
            continue
        lines = [f"🔎 *{raw.lstrip('@').lower()}*"]
        for name, v in res:
            lines.append(f"• {name}: {icon(v)}")
        await update.message.reply_text("\n".join(lines))

async def cmd_free(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    base = ctx.args[0].lstrip("@").lower() if ctx.args else random.choice(WORDS)
    if not re.fullmatch(r"[a-z0-9_.\-]{2,25}", base):
        await update.message.reply_text("Базовый ник должен быть из a-z, 0-9, _ . -")
        return
    cands = [base + s for s in random.sample(SUFFIXES, 5)] + [random.choice(WORDS) + str(random.randint(1, 99)) for _ in range(3)]
    found = []
    for c in cands:
        res = check_nick(c)
        if res is None: continue
        free = [n for n, v in res if v is True]
        taken = [n for n, v in res if v is False]
        if free and not taken:
            found.append(c)
        if len(found) >= 6: break
    if not found:
        await update.message.reply_text("Пока ничего полностью свободного не нашлось. Попробуй другой базовый ник.")
        return
    await update.message.reply_text("✨ *Свободно везде:*\n\n" + "\n".join(f"• `@{c}`" for c in found))

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *Бот поиска юзернеймов*\n\n"
        "Проверяю ник сразу на нескольких площадках: Telegram, Instagram, TikTok, X, YouTube, Reddit, ВК.\n\n"
        "Просто пришли ник — или используй:\n"
        "/check mira\n"
        "/free mira — подобрать свободные варианты\n\n"
        "Бот работает по публичным страницам, поэтому иногда площадка может ответить «не удалось проверить»."
    )

async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await cmd_check(update, ctx)

async def post_init(app):
    try:
        await app.bot.set_my_commands([
            BotCommand("start", "Запустить бота"),
            BotCommand("check", "Проверить ник на площадках"),
            BotCommand("free", "Подобрать свободные варианты"),
            BotCommand("help", "Помощь"),
        ])
    except Exception as e:
        logging.warning("set_my_commands failed: %s", e)

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is not set")
    app = ApplicationBuilder().token(TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(CommandHandler("check", cmd_check))
    app.add_handler(CommandHandler("free", cmd_free))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    logging.info("Bot started")
    # run_polling() manages its own event loop in python-telegram-bot v20+
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
