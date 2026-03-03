import logging
import json
from typing import Dict

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

from . import services, crud, schemas
from .deps import get_db
from sqlalchemy.orm import Session

# states for conversation
EDITING = 1

logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send me an Instagram reel or post URL and I'll generate a blog preview.")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if not url.startswith("http"):
        await update.message.reply_text("Please send a valid URL.")
        return
    await update.message.reply_text("Processing... this may take a moment.")
    try:
        blog = services.process_url(url)
    except Exception as e:
        logger.exception("Processing failed")
        await update.message.reply_text(f"Error processing URL: {e}")
        return
    # save preview temporarily in user_data
    context.user_data["pending_blog"] = blog
    text = f"*Title:* {blog.get('title')}\n\n{blog.get('content')[:1000]}..."
    keyboard = [
        [InlineKeyboardButton("✅ Approve", callback_data="approve")],
        [InlineKeyboardButton("✏️ Edit", callback_data="edit")],
    ]
    await update.message.reply_markdown(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action = query.data
    if action == "approve":
        blog = context.user_data.get("pending_blog")
        if not blog:
            await query.edit_message_text("No blog to approve.")
            return
        # persist
        db: Session = next(get_db())
        blog_in = schemas.BlogCreate(**blog)
        db_blog = crud.create_blog(db, blog_in)
        await query.edit_message_text("Blog saved! You can view it via the API or frontend.")
        context.user_data.pop("pending_blog", None)
    elif action == "edit":
        await query.edit_message_text("Send me the corrected blog JSON (title, content, tags, category) now.")
        return EDITING

async def receive_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        await update.message.reply_text("Invalid JSON, please send again.")
        return EDITING
    # update pending_blog
    blog = context.user_data.get("pending_blog", {})
    blog.update(data)
    context.user_data["pending_blog"] = blog
    await update.message.reply_text("Updated. Press approve when ready.")
    keyboard = [
        [InlineKeyboardButton("✅ Approve", callback_data="approve")],
    ]
    await update.message.reply_text("", reply_markup=InlineKeyboardMarkup(keyboard))
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Canceled.")
    return ConversationHandler.END


def run_telegram_bot():
    token = services.settings.TELEGRAM_TOKEN if hasattr(services.settings, "TELEGRAM_TOKEN") else None
    if not token:
        raise RuntimeError("TELEGRAM_TOKEN not configured")
    app = ApplicationBuilder().token(token).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(button)],
        states={EDITING: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_edit)]},
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))

    app.run_polling()
