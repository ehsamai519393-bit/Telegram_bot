import os
import json
import requests
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
FREEMODEL_API_KEY = os.getenv("FREEMODEL_API_KEY")

async def handle_message(update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    url = "https://api.freemodel.dev/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {FREEMODEL_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "gpt-5.5",
        "stream": True,
        "model_reasoning_effort": "low",
        "messages": [
            {"role": "system", "content": "You are a precise assistant. Answer accurately and academically."},
            {"role": "user", "content": user_text}
        ]
    }

    msg = await update.message.reply_text("صبر کن 😎")

    full_text = ""
    last_text = ""

    try:
        response = requests.post(url, headers=headers, json=payload, stream=True)

        for line in response.iter_lines():
            if line:
                decoded_line = line.decode("utf-8").replace("data: ", "")

                if decoded_line != "[DONE]":
                    try:
                        chunk = json.loads(decoded_line)
                        content = chunk["choices"][0]["delta"].get("content", "")
                        full_text += content

                        if len(full_text) - len(last_text) > 5:
                            await context.bot.edit_message_text(
                                chat_id=update.effective_chat.id,
                                message_id=msg.message_id,
                                text=full_text + "..."
                            )
                            last_text = full_text
                    except Exception:
                        continue

        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=msg.message_id,
            text=full_text or "پاسخی دریافت نشد."
        )

    except Exception as e:
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=msg.message_id,
            text=f"خطا در اتصال: {e}"
        )

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot started")
    app.run_polling()
