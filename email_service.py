import time
import email
import imaplib
import logging
import datetime
from typing import Callable
from email.header import decode_header
from config import GMAIL_USER, GMAIL_APP_PASSWORD, GMAIL_FOLDER, CHECK_INTERVAL_SECONDS
from ai_service import analizar_correo

logger = logging.getLogger(__name__)

def decodificar_cabecera(cabecera: str) -> str:
    if not cabecera:
        return ""
    partes_decodificadas = []
    for texto, encoding in decode_header(cabecera):
        if isinstance(texto, bytes):
            partes_decodificadas.append(texto.decode(encoding or "utf-8", errors="ignore"))
        else:
            partes_decodificadas.append(str(texto))
    return "".join(partes_decodificadas)

def extraer_cuerpo(msg) -> str:
    cuerpo = ""
    if msg.is_multipart():
        for parte in msg.walk():
            tipo = parte.get_content_type()
            disposicion = str(parte.get("Content-Disposition"))
            if "attachment" in disposicion:
                continue
            if tipo == "text/plain":
                cuerpo = parte.get_payload(decode=True).decode(errors="ignore")
                break
            elif tipo == "text/html" and not cuerpo:
                cuerpo = parte.get_payload(decode=True).decode(errors="ignore")
    else:
        cuerpo = msg.get_payload(decode=True).decode(errors="ignore")
    return cuerpo

def monitor_gmail(notificar_fn: Callable[[str], None]):
    logger.info(f"Monitor de Gmail activo en carpeta {GMAIL_FOLDER}...")
    while True:
        mail = None
        try:
            mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
            mail.login(GMAIL_USER, GMAIL_APP_PASSWORD)

            status, _ = mail.select(GMAIL_FOLDER)
            if status != "OK":
                logger.error(f"No se pudo acceder a {GMAIL_FOLDER}. Revisa el nombre en .env")
                time.sleep(CHECK_INTERVAL_SECONDS)
                continue

            hoy = datetime.date.today().strftime("%d-%b-%Y")
            criterio = f'(UNSEEN SINCE "{hoy}")'
            status, mensajes = mail.search(None, criterio)

            if status == "OK":
                ids = mensajes[0].split()
                for mail_id in ids:
                    status, datos = mail.fetch(mail_id, "(RFC822)")
                    for respuesta in datos:
                        if isinstance(respuesta, tuple):
                            msg = email.message_from_bytes(respuesta[1])
                            remitente = decodificar_cabecera(msg.get("From", "Desconocido"))
                            asunto = decodificar_cabecera(msg.get("Subject", "Sin asunto"))

                            cuerpo = extraer_cuerpo(msg)
                            if not cuerpo.strip():
                                continue

                            logger.info(f"Procesando correo prioritario: {asunto}")
                            notificar_fn(f"📬 NUEVO COMUNICADO PRIORITARIO\nDe: {remitente}\nAsunto: {asunto}")

                            resumen = analizar_correo(cuerpo)
                            notificar_fn(resumen)

                            mail.store(mail_id, '+FLAGS', '\\Seen')
                            time.sleep(2)
        except Exception as e:
            logger.error(f"Error en ciclo IMAP: {e}")
        finally:
            if mail is not None:
                try:
                    mail.logout()
                except Exception:
                    pass

        time.sleep(CHECK_INTERVAL_SECONDS)
