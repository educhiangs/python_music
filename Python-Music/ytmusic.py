import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import time
import os

# ================= CONFIG =================
DEVICE = 32  # CABLE Output
SAMPLE_RATE = 48000
CHANNELS = 4   # VB-Cable está en 4 canales

THRESHOLD_START = 0.010
SILENCE_TIME = 3.0
MIN_DURATION = 20
PRE_BUFFER = 1.0

OUTPUT_FOLDER = "grabaciones_pro"
# =========================================

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Ajustes globales (evita errores)
sd.default.samplerate = SAMPLE_RATE
sd.default.channels = CHANNELS

grabando = False
buffer = []
pre_buffer = []
ultimo_sonido = time.time()
inicio_grabacion = 0
contador = 1

def rms(audio):
    return np.sqrt(np.mean(audio**2))

def normalizar(audio):
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val
    return audio

def guardar(audio):
    global contador

    # 🔥 Convertir a stereo real
    if audio.shape[1] > 2:
        audio = audio[:, :2]

    audio = normalizar(audio)

    nombre = f"{OUTPUT_FOLDER}/track_{contador:03d}.wav"
    wav.write(nombre, SAMPLE_RATE, (audio * 32767).astype(np.int16))

    print(f"💾 Guardado: {nombre}")
    contador += 1

def callback(indata, frames, time_info, status):
    global grabando, buffer, pre_buffer, ultimo_sonido, inicio_grabacion

    if status:
        print(status)

    volumen = rms(indata)

    # Buffer previo
    pre_buffer.append(indata.copy())
    max_pre = max(1, int(PRE_BUFFER * SAMPLE_RATE / frames))
    if len(pre_buffer) > max_pre:
        pre_buffer.pop(0)

    # INICIO
    if volumen > THRESHOLD_START:
        if not grabando:
            print("🎧 Inicio detectado")
            grabando = True
            buffer = pre_buffer.copy()
            inicio_grabacion = time.time()

        ultimo_sonido = time.time()
        buffer.append(indata.copy())

    # DURANTE
    elif grabando:
        buffer.append(indata.copy())

        silencio = time.time() - ultimo_sonido
        duracion = time.time() - inicio_grabacion

        if silencio > SILENCE_TIME and duracion > MIN_DURATION:
            print("⏹ Fin detectado")

            audio = np.concatenate(buffer, axis=0)
            guardar(audio)

            grabando = False
            buffer = []
            pre_buffer = []

print("🎶 Grabador PRO+ activo...")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        device=DEVICE,
        dtype='float32',
        blocksize=0,
        latency='low',
        extra_settings=sd.WasapiSettings(),
        callback=callback
    ):
        while True:
            time.sleep(0.5)

except Exception as e:
    print("❌ ERROR:", e)
    print("👉 Verifica VB-Cable, canales y sample rate")