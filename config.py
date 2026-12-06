"""Configuración ajustable: rutas, modelos, umbrales y mapeo gesto -> meme.

Todo lo que quieras "afinar" sin tocar la lógica debería vivir aquí.
"""
from pathlib import Path

# --- Rutas -------------------------------------------------------------
# Rutas relativas a este archivo, no al directorio desde el que se ejecute
# el script, para que `python cat-cam/main.py` también funcione.
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
MEMES_DIR = BASE_DIR / "memes"

# --- Modelos de MediaPipe ------------------------------------------------
# float16 = pesos a media precisión: la mitad de tamaño, misma calidad práctica.
MODELS = {
    "hand": (
        MODELS_DIR / "hand_landmarker.task",
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
        "hand_landmarker/float16/latest/hand_landmarker.task",
    ),
    "face": (
        MODELS_DIR / "face_landmarker.task",
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
        "face_landmarker/float16/latest/face_landmarker.task",
    ),
}

# --- Cámara --------------------------------------------------------------
CAMERA_INDEX = 0

# --- Umbrales ------------------------------------------------------------
HOLD_SECONDS = 0.3  # tiempo que un gesto debe mantenerse antes de cambiar el meme

# Un dedo cuenta como estirado si su punta está al menos esta cantidad de veces
# más lejos de la muñeca que su nudillo. Sube el valor si el puño se confunde
# con mano abierta; bájalo si la mano abierta no se detecta.
FINGER_EXTENDED_RATIO = 1.5

# "pensando": la punta del índice (o del pulgar) debe estar a menos de esta
# distancia de la barbilla, medida en anchos de cara.
THINK_DISTANCE = 0.35

# "eheheh" (🤙): el pulgar cuenta como separado si su punta está al menos esta
# cantidad de veces (en largos de palma) lejos del nudillo del índice.
THUMB_OUT_RATIO = 0.8

# --- Gestos -> memes -------------------------------------------------------
# El orden importa: es la prioridad. El primer gesto que se cumpla gana.
GESTURE_MEMES = {
    "pensando": "thinking-cat.jpg",  # dedo en la barbilla
    "puno": "Punch-cat.jpg",         # puño cerrado
    "eheheh": "eheheh-face.png",     # pulgar y meñique estirados (🤙)
}
NEUTRAL_MEME = "normal face.jpg"  # sin mano
