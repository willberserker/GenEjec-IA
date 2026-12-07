
import re

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties

from reportlab.platypus import Image, Paragraph


def generar_imagen_matematica(
    expresion: str,
    tamano: int = 12
) -> BytesIO:

    expresion = expresion.strip()

    if expresion.startswith("$") and expresion.endswith("$"):
        expresion = expresion[1:-1]

    buffer = BytesIO()

    math_to_image(
        f"${expresion}$",
        buffer,
        prop=FontProperties(size=tamano),
        dpi=300,
        format="png",
        color="black"
    )

    buffer.seek(0)

    return buffer


def latex_a_imagen(
    expresion: str,
    tamano: int = 12
) -> Image:

    buffer = generar_imagen_matematica(
        expresion,
        tamano
    )

    imagen = Image(buffer)

    imagen.drawWidth = imagen.imageWidth * 72 / 300
    imagen.drawHeight = imagen.imageHeight * 72 / 300

    return imagen



def agregar_texto_matematico(
    elementos,
    texto: str,
    estilo,
    tamano: int = 10
):

    partes = re.split(r"(\$[^$]+\$)", texto)

    fragmentos = []

    with TemporaryDirectory() as carpeta:

        for indice, parte in enumerate(partes):

            if parte.startswith("$") and parte.endswith("$"):

                try:

                    buffer = generar_imagen_matematica(
                        parte,
                        tamano
                    )

                    ruta = Path(carpeta) / f"formula_{indice}.png"

                    ruta.write_bytes(buffer.getvalue())

                    imagen = Image(buffer)

                    ancho = imagen.imageWidth * 72 / 300
                    alto = imagen.imageHeight * 72 / 300

                    if ancho > 450:
                        escala = 450 / ancho
                        ancho *= escala
                        alto *= escala

                    fragmentos.append(
                        f'<img src="{ruta.as_posix()}" '
                        f'width="{ancho:.2f}" '
                        f'height="{alto:.2f}" '
                        f'valign="middle"/>'
                    )

                except ValueError:

                    fragmentos.append(escape(parte))

            else:

                fragmentos.append(escape(parte))

        parrafo = Paragraph(
            "".join(fragmentos),
            estilo
        )

        elementos.append(parrafo)

