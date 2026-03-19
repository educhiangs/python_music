import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import time
import os
import threading
import tkinter as tk

# CONFIG
SAMPLE_RATE = 48000
CHANNELS = 2
DEVICE = 32

THRESHOLD_START = 0.010
SILENCE_TIME = 3.0
MIN_DURATION = 20
PRE_BUFFER = 1.0

OUTPUT_FOLDER = "grabaciones_pro"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

grabando = False
corriendo = False
buffer = []
pre_buffer = []
ultimo_sonido = time.time()
inicio_grabacion = 0
contador = 1

def rms(audio):
    return np.sqrt(np.mean(audio**2))

def guardar(audio):
    global contador
    nombre = f"{OUTPUT_FOLDER}/track_{contador:03d}.wav"
    wav.write(nombre, SAMPLE_RATE, (audio * 32767).astype(np.int16))
    contador += 1

def audio_loop():
    global grabando, buffer, pre_buffer, ultimo_sonido, inicio_grabacion

    def callback(indata, frames, time_info, status):
        global grabando, buffer, pre_buffer, ultimo_sonido, inicio_grabacion

        volumen = rms(indata)

        pre_buffer.append(indata.copy())
        if len(pre_buffer) > int(PRE_BUFFER * SAMPLE_RATE / frames):
            pre_buffer.pop(0)

        if volumen > THRESHOLD_START:
            if not grabando:
                log("🎧 Inicio canción")
                grabando = True
                buffer = pre_buffer.copy()
                inicio_grabacion = time.time()

            ultimo_sonido = time.time()
            buffer.append(indata.copy())

        elif grabando:
            buffer.append(indata.copy())
            silencio = time.time() - ultimo_sonido
            duracion = time.time() - inicio_grabacion

            if silencio > SILENCE_TIME and duracion > MIN_DURATION:
                log("💾 Guardando canción")
                audio = np.concatenate(buffer, axis=0)
                guardar(audio)
                grabando = False
                buffer = []
                pre_buffer = []

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS, device=DEVICE, callback=callback):
        while corriendo:
            time.sleep(0.5)

def iniciar():
    global corriendo
    corriendo = True
    threading.Thread(target=audio_loop, daemon=True).start()
    log("▶️ Grabando...")

def detener():
    global corriendo
    corriendo = False
    log("⏹ Detenido")

def log(msg):
    texto.insert(tk.END, msg + "\n")
    texto.see(tk.END)

# UI
ventana = tk.Tk()
ventana.title("Grabador PRO")

btn_iniciar = tk.Button(ventana, text="Iniciar", command=iniciar)
btn_iniciar.pack()

btn_detener = tk.Button(ventana, text="Detener", command=detener)
btn_detener.pack()

texto = tk.Text(ventana, height=15, width=50)
texto.pack()

ventana.mainloop()