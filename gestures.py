"""Reglas que convierten los puntos de mano y cara en un nombre de gesto."""
import numpy as np

import config

# Índices de MediaPipe. Mano: 0 muñeca, 4 punta pulgar, 5 y 9 nudillos de índice
# y medio, 8 punta índice; (nudillo, punta) de índice, medio, anular y meñique.
_WRIST, _THUMB_TIP, _INDEX_TIP = 0, 4, 8
_INDEX_KNUCKLE, _MIDDLE_KNUCKLE = 5, 9
_FINGERS = ((5, 8), (9, 12), (13, 16), (17, 20))
# Cara: 152 barbilla, 17 labio inferior, 234/454 bordes de la cara.
_CHIN, _LOWER_LIP, _FACE_L, _FACE_R = 152, 17, 234, 454


def _pt(lm, w, h):
    # x e y vienen normalizados por separado: pasarlos a píxeles para que las
    # distancias no se deformen en imágenes que no son cuadradas.
    return np.array([lm.x * w, lm.y * h, lm.z * w])


def _extended_flags(hand, w, h):
    """Índice, medio, anular y meñique: True si el dedo está estirado."""
    wrist = _pt(hand[_WRIST], w, h)
    return [
        np.linalg.norm(_pt(hand[tip], w, h) - wrist)
        > np.linalg.norm(_pt(hand[knuckle], w, h) - wrist) * config.FINGER_EXTENDED_RATIO
        for knuckle, tip in _FINGERS
    ]


def _thumb_out(hand, w, h):
    """Pulgar separado de la palma (punta lejos del nudillo del índice)."""
    palm = np.linalg.norm(_pt(hand[_MIDDLE_KNUCKLE], w, h) - _pt(hand[_WRIST], w, h))
    gap = np.linalg.norm(_pt(hand[_THUMB_TIP], w, h) - _pt(hand[_INDEX_KNUCKLE], w, h))
    return gap > palm * config.THUMB_OUT_RATIO


def is_fist(hand, w, h):
    return not any(_extended_flags(hand, w, h))


def is_thinking(hand, face, w, h):
    """Punta del índice o del pulgar tocando la zona de la barbilla."""
    if face is None:
        return False
    chin = (_pt(face[_CHIN], w, h) + _pt(face[_LOWER_LIP], w, h)) / 2
    face_width = np.linalg.norm(_pt(face[_FACE_L], w, h) - _pt(face[_FACE_R], w, h))
    tips = (_pt(hand[_INDEX_TIP], w, h), _pt(hand[_THUMB_TIP], w, h))
    nearest = min(np.linalg.norm(tip - chin) for tip in tips)
    return nearest < face_width * config.THINK_DISTANCE


def is_eheheh(hand, w, h):
    """Gesto de "llámame" 🤙: pulgar y meñique estirados, el resto doblado."""
    return _extended_flags(hand, w, h) == [False, False, False, True] and _thumb_out(hand, w, h)


def classify(hands, face, w, h):
    """Nombre del gesto de mayor prioridad que cumpla alguna mano, o None."""
    rules = {
        "pensando": lambda hand: is_thinking(hand, face, w, h),
        "puno": lambda hand: is_fist(hand, w, h),
        "eheheh": lambda hand: is_eheheh(hand, w, h),
    }
    # config.GESTURE_MEMES define el orden de prioridad.
    for name in config.GESTURE_MEMES:
        if any(rules[name](hand) for hand in hands):
            return name
    return None


class HoldFilter:
    """Evita parpadeos: un gesto nuevo solo se acepta si dura HOLD_SECONDS."""

    def __init__(self, hold_seconds, initial=None):
        self.hold_seconds = hold_seconds
        self.current = initial
        self._candidate = None
        self._since = 0.0

    def update(self, raw, now):
        if raw == self.current:
            self._candidate = None
        elif raw != self._candidate:
            self._candidate, self._since = raw, now
        elif now - self._since >= self.hold_seconds:
            self.current, self._candidate = raw, None
        return self.current
