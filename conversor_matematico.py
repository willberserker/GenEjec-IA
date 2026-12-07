from pathlib import Path
from copy import deepcopy
from functools import lru_cache
from latex2mathml.converter import convert
from lxml import etree


# Ubicación del transformador matemático portable
RUTA_XSL = (
    Path(__file__).resolve().parent
    / "recursos"
    / "mathml_a_omml.xsl"
)

@lru_cache(maxsize=1)
def cargar_transformador():
    if not RUTA_XSL.is_file():
        raise FileNotFoundError(
            f"No se encontró el transformador matemático: {RUTA_XSL}"
        )

    archivo_xsl = etree.parse(str(RUTA_XSL))

    return etree.XSLT(archivo_xsl)

def latex_a_omml(expresion):
    if not expresion.strip():
        raise ValueError(
            "La expresión matemática está vacía."
        )

    # Convertir LaTeX a MathML
    mathml = convert(expresion)

    # Interpretar el contenido XML
    elemento_mathml = etree.fromstring(
        mathml.encode("utf-8")
    )

    # Convertir MathML a OMML
    transformador = cargar_transformador()
    resultado = transformador(elemento_mathml)

    # Devolver la ecuación de Word
    return deepcopy(resultado.getroot())