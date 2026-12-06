"""Punto de entrada: bucle principal y ventanas."""
import time

import cv2

import config
import gestures
from detector import Detector
 

def open_camera():
    # OpenCV elige el backend según la plataforma; si el primero falla probamos
    # los demás antes de rendirnos.
    for api in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
        cap = cv2.VideoCapture(config.CAMERA_INDEX, api)
        if cap.isOpened() and cap.read()[0]:
            return cap
        cap.release()
    raise SystemExit(
        f"No se pudo abrir la cámara {config.CAMERA_INDEX}. Revisa que ninguna otra "
        "app la esté usando y que Windows permita el acceso a la cámara."
    )


def load_memes(height):
    """Carga cada meme (incluido el neutral) ya escalado al alto de la cámara."""
    memes = {}
    for name, filename in {**config.GESTURE_MEMES, None: config.NEUTRAL_MEME}.items():
        img = cv2.imread(str(config.MEMES_DIR / filename))
        if img is None:
            raise SystemExit(f"No se pudo leer el meme: {config.MEMES_DIR / filename}")
        scale = height / img.shape[0]
        memes[name] = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return memes


def draw_hands(frame, hands):
    h, w = frame.shape[:2]
    for hand in hands:
        for lm in hand:
            cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 3, (0, 255, 0), -1)


def main():
    cap = open_camera()
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    memes = load_memes(height)
    hold = gestures.HoldFilter(config.HOLD_SECONDS)
    start = time.monotonic()

    print("Listo. Pulsa 'q' o Esc en la ventana de la cámara para salir.")
    with Detector() as detector:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)  # espejo: se siente natural
            h, w = frame.shape[:2]

            now = time.monotonic()
            hands, face = detector.detect(frame, int((now - start) * 1000))
            raw = gestures.classify(hands, face, w, h)
            shown = hold.update(raw, now)

            draw_hands(frame, hands)
            cv2.putText(frame, f"gesto: {raw or '-'}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.imshow("Camara", frame)
            cv2.imshow("Meme", memes[shown])

            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
