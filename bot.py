import os
import subprocess
from telegram.ext import Application, CommandHandler, MessageHandler, filters

# =========================================================================
# টোকেনটি আমরা পরে Render ওয়েবসাইট থেকে যোগ করবো, তাই এখানে কিছু করার দরকার নেই
# =========================================================================
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

DOWNLOAD_DIR = "/tmp/downloads"

def download_audio_from_youtube(url):
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    command = [
        "yt-dlp",
        "--extract-audio",
        "--audio-format", "mp3",
        "--output", f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
        "--no-warnings",
        url
    ]
    try:
        subprocess.run(command, check=True, timeout=300)
        for f in os.listdir(DOWNLOAD_DIR):
            if f.endswith('.mp3'):
                return os.path.join(DOWNLOAD_DIR, f)
        return None
    except Exception as e:
        print(f"Download Error: {e}")
        return None

async def start(update, context):
    await update.message.reply_text("আমাকে একটি ইউটিউব লিঙ্ক পাঠান, আমি সেটিকে অডিও বানিয়ে দেব।")

async def handle_message(update, context):
    url = update.message.text
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("এটা কোনো ইউটিউব লিঙ্ক নয়। দয়া করে সঠিক লিঙ্ক দিন।")
        return
        
    await update.message.reply_text("লিঙ্ক পেয়েছি। অডিও তৈরি করছি, দয়া করে অপেক্ষা করুন...")
    
    try:
        audio_file_path = download_audio_from_youtube(url)
        if audio_file_path:
            await context.bot.send_audio(chat_id=update.effective_chat.id, audio=open(audio_file_path, 'rb'))
            os.remove(audio_file_path)
        else:
            await update.message.reply_text("দুঃখিত, কোনো একটি সমস্যার কারণে অডিওটি তৈরি করা যায়নি।")
    except Exception as e:
        print(f"Main Error: {e}")
        await update.message.reply_text("একটি গুরুতর সমস্যা হয়েছে। আবার চেষ্টা করুন।")

if __name__ == '__main__':
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("বট চালু হচ্ছে...")
    application.run_polling()