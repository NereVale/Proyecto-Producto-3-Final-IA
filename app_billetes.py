"""Identifica un billete - App de escritorio con Tkinter.

Archivos necesarios en la MISMA carpeta que este script:
    keras_model.h5   (modelo exportado de Teachable Machine, formato Keras)
    labels.txt       (etiquetas exportadas junto con el modelo)

Instalación de dependencias:
    pip install tensorflow pillow numpy opencv-python pyttsx3
"""

import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
import numpy as np
import pyttsx3
from PIL import Image, ImageOps, ImageTk
from tensorflow.keras.models import load_model

# ---------------------------------------------------------------- Configuración
BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_MODELO = os.path.join(BASE, "keras_model.h5")
RUTA_ETIQUETAS = os.path.join(BASE, "labels.txt")

TAMANO_MODELO = (224, 224)   # tamaño de entrada de Teachable Machine
UMBRAL = 0.60                # confianza mínima para aceptar la respuesta
ANCHO_VISTA, ALTO_VISTA = 480, 360


# ---------------------------------------------------------------- Lógica del modelo
def cargar_etiquetas(ruta):
    """Lee labels.txt. Cada línea suele ser '0 Billete 20' -> 'Billete 20'."""
    etiquetas = []
    with open(ruta, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split(" ", 1)
            if len(partes) == 2 and partes[0].isdigit():
                etiquetas.append(partes[1].strip())
            else:
                etiquetas.append(linea)
    return etiquetas


def preparar_imagen(imagen_pil):
    """Mismo preprocesamiento que usa Teachable Machine."""
    imagen = ImageOps.fit(imagen_pil.convert("RGB"), TAMANO_MODELO, Image.Resampling.LANCZOS)
    datos = np.asarray(imagen, dtype=np.float32)
    datos = (datos / 127.5) - 1.0
    return np.expand_dims(datos, axis=0)


def hablar(texto):
    """Reproduce el texto como audio sin congelar la ventana."""
    def _reproducir():
        try:
            motor = pyttsx3.init()
            motor.setProperty("rate", 150)
            for voz in motor.getProperty("voices"):
                nombre = (voz.name + " " + str(voz.languages)).lower()
                if "spanish" in nombre or "es-" in nombre or "es_" in nombre or "español" in nombre:
                    motor.setProperty("voice", voz.id)
                    break
            motor.say(texto)
            motor.runAndWait()
        except Exception as error:
            print("No se pudo reproducir el audio:", error)

    threading.Thread(target=_reproducir, daemon=True).start()


# ---------------------------------------------------------------- Interfaz
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Identifica un billete o moneda")
        self.resizable(False, False)
        self.configure(bg="#F4F4F4", padx=20, pady=15)

        # Modelo y etiquetas
        self.modelo = load_model(RUTA_MODELO, compile=False)
        self.etiquetas = cargar_etiquetas(RUTA_ETIQUETAS)

        # Estado
        self.imagen_pil = None      # imagen cargada desde archivo
        self.frame_pil = None       # último cuadro de la cámara
        self.camara = None
        self.job_camara = None
        self.foto_tk = None

        self._crear_widgets()
        self.protocol("WM_DELETE_WINDOW", self._cerrar)

    def _crear_widgets(self):
        tk.Label(self, text="Identifica un billete o moneda", font=("Segoe UI", 22, "bold"),
                 bg="#F4F4F4", fg="#222222").pack(pady=(0, 12))

        # Recuadro de imagen / cámara
        marco = tk.Frame(self, bg="#999999", padx=2, pady=2)
        marco.pack()
        # El marco tiene tamaño fijo en píxeles; el Label se ajusta a él
        marco.configure(width=ANCHO_VISTA + 4, height=ALTO_VISTA + 4)
        marco.pack_propagate(False)
        self.vista = tk.Label(marco, bg="white", text="Carga una imagen o activa la cámara",
                              fg="#777777", compound="center")
        self.vista.pack(fill="both", expand=True)

        # Botones Cargar imagen / Cámara
        fila = tk.Frame(self, bg="#F4F4F4")
        fila.pack(pady=12)
        estilo = dict(font=("Segoe UI", 12), width=14, relief="flat", cursor="hand2")
        tk.Button(fila, text="Cargar imagen", bg="#4A90D9", fg="white",
                  command=self.cargar_imagen, **estilo).grid(row=0, column=0, padx=8)
        tk.Button(fila, text="Cámara", bg="#4A90D9", fg="white",
                  command=self.iniciar_camara, **estilo).grid(row=0, column=1, padx=8)

        # Botón Enviar
        tk.Button(self, text="Enviar", font=("Segoe UI", 13, "bold"), bg="#2E9E5B",
                  fg="white", width=20, relief="flat", cursor="hand2",
                  command=self.enviar).pack(pady=(0, 12))

        # Resultado
        self.resultado = tk.Label(self, text="", font=("Segoe UI", 16, "bold"),
                                  bg="#F4F4F4", fg="#222222")
        self.resultado.pack(pady=(0, 5))

    # ------------------------------------------------------------ Mostrar imagen
    def _mostrar(self, imagen_pil):
        copia = imagen_pil.copy()
        copia.thumbnail((ANCHO_VISTA, ALTO_VISTA))
        self.foto_tk = ImageTk.PhotoImage(copia)
        self.vista.configure(image=self.foto_tk, text="")

    # ------------------------------------------------------------ Cargar imagen
    def cargar_imagen(self):
        self._detener_camara()
        ruta = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp *.webp")])
        if not ruta:
            return
        try:
            self.imagen_pil = Image.open(ruta).convert("RGB")
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{error}")
            return
        self.frame_pil = None
        self.resultado.configure(text="")
        self._mostrar(self.imagen_pil)

    # ------------------------------------------------------------ Cámara
    def iniciar_camara(self):
        self._detener_camara()
        self.camara = cv2.VideoCapture(0)
        if not self.camara.isOpened():
            self.camara = None
            messagebox.showwarning(
                "Cámara no disponible",
                "No se pudo abrir la cámara. Usa el botón 'Cargar imagen'.")
            return
        self.imagen_pil = None
        self.resultado.configure(text="")
        self._actualizar_camara()

    def _actualizar_camara(self):
        if self.camara is None:
            return
        ok, frame = self.camara.read()
        if ok:
            self.frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            self._mostrar(self.frame_pil)
        self.job_camara = self.after(30, self._actualizar_camara)

    def _detener_camara(self):
        if self.job_camara is not None:
            self.after_cancel(self.job_camara)
            self.job_camara = None
        if self.camara is not None:
            self.camara.release()
            self.camara = None

    # ------------------------------------------------------------ Enviar / identificar
    def enviar(self):
        if self.camara is not None and self.frame_pil is not None:
            imagen = self.frame_pil          # captura el cuadro actual
            self._detener_camara()           # congela la imagen
            self._mostrar(imagen)
        elif self.imagen_pil is not None:
            imagen = self.imagen_pil
        else:
            messagebox.showinfo("Sin imagen", "Primero carga una imagen o usa la cámara.")
            return

        predicciones = self.modelo.predict(preparar_imagen(imagen), verbose=0)[0]
        indice = int(np.argmax(predicciones))
        confianza = float(predicciones[indice])

        if confianza < UMBRAL:
            texto = "No se pudo identificar el billete o moneda"
            self.resultado.configure(text=f"{texto} ({confianza:.0%})", fg="#C0392B")
            hablar("No pude identificar el billete o moneda. Intenta con otra imagen.")
        else:
            nombre = self.etiquetas[indice]
            self.resultado.configure(text=f"Es: {nombre} ({confianza:.0%})", fg="#1E7B45")
            hablar(f"Es {nombre}")

    def _cerrar(self):
        self._detener_camara()
        self.destroy()


if __name__ == "__main__":
    for ruta in (RUTA_MODELO, RUTA_ETIQUETAS):
        if not os.path.exists(ruta):
            raise SystemExit(f"Falta el archivo: {ruta}")
    App().mainloop()
