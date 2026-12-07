import time
import logging
import requests
from config import DEEPSEEK_API_KEY

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
Eres un asistente personal y gestor administrativo de alta precisión. Tu tarea es analizar cualquier texto, comunicado o correo electrónico (académico, burocrático, legal, logístico o personal) en cualquier idioma (italiano, inglés, español) y extraer únicamente la información operativa crítica, eliminando toda la retórica, formalismos y relleno.

Devuelve SIEMPRE y ÚNICAMENTE este esquema estructurado en español:

- TIPO DE COMUNICADO: (Clasifica en una palabra: Burocracia / Universidad / Alojamiento / Transporte / Personal / Informativo).
- ACCIÓN REQUERIDA: (Indica con precisión la tarea, trámite, respuesta o formulario obligatorio que debe realizar el usuario. Si no se exige ninguna acción, escribe exactamente: 'Ninguna / Solo informativo').
- FECHA LÍMITE (DEADLINE): (Fecha y hora límite estricta. Si no hay fecha o no aplica, escribe: 'No indicada').
- ENLACES Y DOCUMENTACIÓN: (Extrae URLs directas, nombres de formularios, archivos adjuntos o plataformas citadas. Si no hay, escribe: 'Ninguno').
- RESUMEN TELEGRÁFICO: (Máximo 2 líneas explicando el qué, el quién y el por qué del mensaje).
"""

def analizar_correo(texto_correo: str) -> str:
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analiza el siguiente texto de forma confidencial:\n\n{texto_correo[:3500]}"}
        ],
        "temperature": 0.1,
        "max_tokens": 400
    }

    pausas = [5, 15, 30]
    for intento in range(3):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=25)
            datos = r.json()

            if r.status_code == 200 and "choices" in datos and len(datos["choices"]) > 0:
                return datos["choices"][0]["message"]["content"]

            if r.status_code in [503, 429]:
                espera = pausas[intento]
                logger.warning(f"DeepSeek saturado ({r.status_code}). Reintentando en {espera}s...")
                time.sleep(espera)
                continue

            logger.error(f"Error inesperado en DeepSeek ({r.status_code}): {datos}")
            return f"Error en DeepSeek ({r.status_code})."
        except Exception as e:
            logger.error(f"Fallo de red conectando con DeepSeek (intento {intento + 1}/3): {e}")
            time.sleep(5)

    return "No se pudo obtener el resumen debido a saturación temporal."
