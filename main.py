import asyncio
import logging
import threading
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from config import TELEGRAM_TOKEN, AUTHORIZED_USER_ID, GMAIL_FOLDER
from ai_service import analizar_correo
from email_service import monitor_gmail

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

def enviar_telegram(mensaje: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": AUTHORIZED_USER_ID,
        "text": mensaje
    }
    try:
        r = requests.post(url, json=payload, timeout=15)
        if r.status_code != 200:
            logger.error(f"Telegram Error ({r.status_code}): {r.text}")
    except Exception as e:
        logger.error(f"Error enviando mensaje a Telegram: {e}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != AUTHORIZED_USER_ID:
        return
    texto_recibido = update.message.text
    await update.message.reply_text("⏳ Analizando texto enviado...")
    resultado = await asyncio.to_thread(analizar_correo, texto_recibido)
    await update.message.reply_text(resultado)

if __name__ == '__main__':
    hilo_correo = threading.Thread(
        target=monitor_gmail,
        args=(enviar_telegram,),
        daemon=True
    )
    hilo_correo.start()

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    logger.info(f"Bot activo. Vigilando {GMAIL_FOLDER} y mensajes directos.")
    app.run_polling()
