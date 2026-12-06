# Cat-Cam 🐱

Un programa que mira tu cámara, detecta gestos de mano y cara con MediaPipe y muestra el meme de gato que corresponde.

| Lo que haces | Meme |
|---|---|
| Sin mano en cámara | `normal face.jpg` |
| Puño cerrado | `Punch-cat.jpg` |
| Punta del índice o del pulgar en la barbilla | `thinking-cat.jpg` |
| Gesto de "llámame" 🤙 (pulgar y meñique estirados, el resto doblado) | `eheheh-face.png` |

Si se cumplen dos gestos a la vez, gana el de más arriba en la tabla de prioridad (ver [Configuración](#configuración)).

## Requisitos

- Windows con una cámara web.
- Python **3.11 o 3.12** (MediaPipe no publica versiones para 3.13 o superior). El entorno actual usa 3.12.10.
- Dependencias, ya instaladas en `.venv`:
  - `mediapipe`
  - `numpy`
  - `opencv-contrib-python`

> No agregues `opencv-python` además de `opencv-contrib-python`: los dos instalan el mismo módulo `cv2` y se pisan entre sí.

Los modelos de MediaPipe (`hand_landmarker.task` y `face_landmarker.task`) se descargan solos a `models/` la primera vez desde `storage.googleapis.com`. Ya están descargados.

## Cómo ejecutarlo

```powershell
cd D:\Proyectos-codigos\HandTracking\cat-cam
.venv\Scripts\python.exe main.py
```

Se abren dos ventanas:

- **Camara**: tu imagen en espejo, con los puntos de la mano en verde y el texto `gesto:` con lo que se detecta en ese instante.
- **Meme**: el meme que corresponde al gesto.

Para salir, pulsa `q` o `Esc` en la ventana de la cámara.

## Cómo funciona

```
cámara ──> Detector (MediaPipe) ──> classify() ──> HoldFilter ──> ventana Meme
           manos + cara             nombre de gesto   estabiliza
```

1. `main.py` lee un frame de la cámara y lo voltea en espejo.
2. `Detector` (en `detector.py`) obtiene los 21 puntos de cada mano (hasta 2) y los 478 puntos de la cara.
3. `classify()` (en `gestures.py`) recorre los gestos por orden de prioridad y devuelve el primero que cumpla alguna mano.
4. `HoldFilter` solo acepta un gesto nuevo si se mantiene `HOLD_SECONDS`, para que el meme no parpadee.

### Reglas de los gestos

Las distancias se calculan en píxeles y en 3D, para que la rotación de la mano no las deforme.

- **Dedo estirado:** la punta está al menos `FINGER_EXTENDED_RATIO` veces más lejos de la muñeca que su nudillo.
- **Puño:** ninguno de los cuatro dedos (índice, medio, anular, meñique) está estirado.
- **Pensando:** la punta del índice o del pulgar está cerca del punto medio entre el labio inferior y la barbilla. Se mide en anchos de cara y necesita que se vea la cara.
- **Eheheh (🤙):** solo el meñique está estirado y el pulgar está separado de la palma. No depende de la posición de la mano.

## Estructura

```
cat-cam/
├── main.py            # bucle principal y ventanas
├── detector.py        # modelos y detección de MediaPipe
├── gestures.py        # reglas de gestos y HoldFilter
├── config.py          # rutas, umbrales y mapeo gesto -> meme
├── requirements.txt
├── memes/             # imágenes de los memes
├── models/            # modelos .task de MediaPipe
└── MemeScan.py        # archivo sobrante ("Hello World"), sin uso
```

## Configuración

Todo lo que se puede afinar está en `config.py`.

| Ajuste | Qué hace | Cuándo cambiarlo |
|---|---|---|
| `CAMERA_INDEX` | Número de la cámara (0 = la primera). | Si usas otra cámara. |
| `HOLD_SECONDS` | Tiempo que un gesto debe mantenerse (0.3 s). | Más alto = menos parpadeo, pero más lento. |
| `FINGER_EXTENDED_RATIO` | Qué tan lejos debe estar la punta para contar como estirada (1.5). | Si el puño se confunde con mano abierta, súbelo. Si un dedo estirado no se detecta, bájalo. |
| `THINK_DISTANCE` | Qué tan cerca de la barbilla debe estar el dedo, en anchos de cara (0.35). | Si "pensando" se activa de más o de menos. |
| `THUMB_OUT_RATIO` | Qué tan separado debe estar el pulgar de la palma (0.8). | Si el 🤙 no se reconoce. |
| `GESTURE_MEMES` | Gesto -> archivo de meme. **El orden es la prioridad.** | Para cambiar memes o prioridades. |
| `NEUTRAL_MEME` | Meme cuando no hay gesto. | |

### Cambiar o agregar un meme

1. Copia la imagen a `memes/`.
2. Cambia el nombre del archivo en `GESTURE_MEMES` o `NEUTRAL_MEME`.
3. Para un gesto nuevo, agrega su regla en `classify()`, dentro de `rules` en `gestures.py`.

## Problemas conocidos y solución de errores

- **"No se pudo abrir la cámara":** cierra otras apps que la usen y revisa en Configuración de Windows -> Privacidad -> Cámara que el acceso esté permitido. Si Windows la ve como desconectada, vuelve a conectarla o actívala.
- **No detecta la mano o la cara:** busca más luz. La mano y la cara deben quedar dentro de la imagen, y la cámara de frente, no de lado.
- **"pensando" nunca se activa:** el modelo de cara necesita ver la cara de frente.
- **Puntos verdes en la mano, pero el gesto no cambia:** es un umbral. Ajusta los valores de la tabla de arriba mirando el texto `gesto:`.

## Estado del proyecto

- La lógica de gestos está probada con puntos sintéticos y con la imagen `eheheh-face.png`, que se reconoce como `eheheh`.
- El pipeline completo con la cámara corre a unos 27 fps.
- **Pendiente:** probar los cuatro gestos con tu mano real. Es posible que haya que afinar los umbrales de `config.py` con tu cámara y tu luz.
- Ideas futuras: más gestos, un modo sin ventana de cámara, o mostrar el meme encima del video.
