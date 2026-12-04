"""
Corre cada script, guarda su salida en capturas/*.txt y la dibuja como imagen de consola
(capturas/*.png) para usarla como evidencia en el informe y la presentación.
Ejecutar al final:  python generar_capturas.py
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

SCRIPTS = [
    ("01_caso_base", "simulacion.py"),
    ("02_prueba_carga", "prueba_carga.py"),
    ("03_mejoras", "mejoras.py"),
]
FONDO, TEXTO, PROMPT, BARRA = "#1e1e1e", "#d4d4d4", "#6a9955", "#2d2d2d"


def fuente(tam):
    for ruta in ["DejaVuSansMono.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                 "C:/Windows/Fonts/consola.ttf", "/System/Library/Fonts/Menlo.ttc"]:
        try:
            return ImageFont.truetype(ruta, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def dibujar(comando, salida, ruta_png):
    f = fuente(15)
    lineas = [f"$ {comando}"] + salida.rstrip("\n").split("\n")
    alto_linea = 20
    ancho = max(f.getlength(l) for l in lineas) + 40
    alto = alto_linea * len(lineas) + 60
    img = Image.new("RGB", (int(ancho), alto), FONDO)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, ancho, 28], fill=BARRA)
    for i, color in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        d.ellipse([12 + i * 20, 9, 24 + i * 20, 21], fill=color)
    d.text((80, 6), "simulacion-servicio-tecnico", font=fuente(13), fill="#9d9d9d")
    for i, l in enumerate(lineas):
        d.text((20, 40 + i * alto_linea), l, font=f, fill=PROMPT if i == 0 else TEXTO)
    img.save(ruta_png)


if __name__ == "__main__":
    os.makedirs("capturas", exist_ok=True)
    for nombre, script in SCRIPTS:
        salida = subprocess.run([sys.executable, script], capture_output=True, text=True,
                                encoding="utf-8", check=True,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
        with open(f"capturas/{nombre}.txt", "w", encoding="utf-8") as fh:
            fh.write(salida)
        dibujar(f"python {script}", salida, f"capturas/{nombre}.png")
        print(f"capturas/{nombre}.png")
