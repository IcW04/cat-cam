"""Todo lo relacionado con MediaPipe: modelos y detección de manos y cara."""
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

import config


def ensure_models():
    """Descarga los modelos .task que falten en models/."""
    config.MODELS_DIR.mkdir(exist_ok=True)
    for name, (path, url) in config.MODELS.items():
        if path.exists():
            continue
        print(f"Descargando modelo '{name}'...")
        # Se descarga a un .part y luego se renombra: si la descarga se corta,
        # no queda un .task a medias que la próxima vez parezca válido.
        tmp = path.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(path)
        print(f"  -> {path.name} ({path.stat().st_size / 1e6:.1f} MB)")


class Detector:
    """Detecta manos y cara en frames de video (modo VIDEO: sigue entre frames)."""

    def __init__(self):
        ensure_models()
        video = vision.RunningMode.VIDEO
        self._hands = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=str(config.MODELS["hand"][0])),
                running_mode=video,
                num_hands=2,
            )
        )
        self._face = vision.FaceLandmarker.create_from_options(
            vision.FaceLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=str(config.MODELS["face"][0])),
                running_mode=video,
                num_faces=1,
            )
        )

    def detect(self, frame_bgr, timestamp_ms):
        """Devuelve (manos, cara): lista de manos (21 puntos c/u) y los 478 puntos
        de la cara, o None si no hay cara. Los puntos tienen x, y normalizados 0-1.

        timestamp_ms debe crecer en cada llamada.
        """
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        hands = self._hands.detect_for_video(image, timestamp_ms).hand_landmarks
        faces = self._face.detect_for_video(image, timestamp_ms).face_landmarks
        return hands, (faces[0] if faces else None)

    def close(self):
        self._hands.close()
        self._face.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
