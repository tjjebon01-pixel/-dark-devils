
import os
import tempfile
import threading
from flask import Flask
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
import fal_client

app = Flask(__name__)

@app.get("/")
def home():
    return "DARK DEVILS is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🖤 Welcome to DARK DEVILS!\n"
        "Send me a photo to create an AI video."
    )

async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎬 Creating your AI video. Please wait...")

    try:
        image = await update.message.photo[-1].get_file()

        with tempfile.NamedTemporaryFile(suffix=".jpg") as f:
            await image.download_to_drive(f.name)

            image_url = fal_client.upload_file(f.name)

            result = fal_client.subscribe(
                "fal-ai/ovi/image-to-video",
                arguments={
                    "prompt": "Create a beautiful cinematic video. "
                              "The person moves naturally, with gentle "
                              "camera movement and realistic motion.",
                    "image_url": image_url
                }
            )

        video_url = result["video"]["url"]
        await update.message.reply_video(video=video_url)

    except Exception as e:
        print("ERROR:", e)
        await update.message.reply_text(
            "Sorry! Video generation failed. Please try again."
        )

async def main():
    token = os.environ["TELEGRAM_BOT_TOKEN"]

    bot = Application.builder().token(token).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(MessageHandler(filters.PHOTO, photo))

    await bot.initialize()
    await bot.start()
    await bot.updater.start_polling()
    await bot.bot.send_message(
        chat_id=os.environ["ADMIN_CHAT_ID"],
        text="DARK DEVILS is online!"
    )

    import asyncio
    while True:
        await asyncio.sleep(3600)

def run_bot():
    import asyncio
    asyncio.run(main())

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
