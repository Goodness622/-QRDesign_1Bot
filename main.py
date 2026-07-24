import logging
import os
from io import BytesIO

import qrcode
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "👋 Welcome to QRDesign_1Bot!\n\n"
        "📝 Send me any text and I'll count words/characters for you.\n"
        "🔳 Use /qr <text> to generate a QR code.\n\n"
        "Type /help to see this again."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Commands:\n"
        "/start - Welcome message\n"
        "/help - Show this help message\n"
        "/qr <text or link> - Generate a QR code\n\n"
        "Just send any plain text message and I'll automatically reply "
        "with its word count, character count, and line count."
    )


async def qr_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Please provide some text or a link after /qr.\n"
            "Example: /qr https://example.com"
        )
        return

    text = " ".join(context.args)

    qr_img = qrcode.make(text)
    buffer = BytesIO()
    qr_img.save(buffer, format="PNG")
    buffer.seek(0)

    await update.message.reply_photo(
        photo=buffer,
        caption=f"✅ QR code generated for:\n{text}",
    )


async def count_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text
    if not text:
        return

    words = len(text.split())
    chars = len(text)
    chars_no_spaces = len(text.replace(" ", "").replace("\n", ""))
    lines = text.count("\n") + 1

    reply = (
        "📊 Text stats:\n"
        f"• Words: {words}\n"
        f"• Characters (with spaces): {chars}\n"
        f"• Characters (no spaces): {chars_no_spaces}\n"
        f"• Lines: {lines}"
    )
    await update.message.reply_text(reply)


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "BOT_TOKEN environment variable is not set. "
            "Add it in Railway's Variables tab (get the token from @BotFather)."
        )

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("qr", qr_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, count_text)
    )

    logger.info("Bot started. Polling for updates...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
