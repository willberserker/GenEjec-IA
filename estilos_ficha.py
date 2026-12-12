
from pathlib import Path

# Rutas de los recursos del proyecto
DIRECTORIO_BASE = Path(__file__).resolve().parent
DIRECTORIO_RECURSOS = DIRECTORIO_BASE / "recursos"
RUTA_LOGOTIPO = (
    DIRECTORIO_RECURSOS / "imagenes" / "logo_genejec.png"
)

# Identidad institucional
NOMBRE_PROYECTO = "GenEjec-IA"

LEMA_PROYECTO = (
    "La práctica hace al maestro; "
    "la IA crea la práctica"
)

# Colores generales
COLORES = {
    "principal": "#123B60",
    "secundario": "#0284C7",
    "texto": "#1E293B",
    "texto_secundario": "#475569",
    "fondo": "#FFFFFF",
    "borde": "#CBD5E1",
    "cuadricula": "#CBD5E1",
    "solucionario": "#6D28D9",
    "fondo_solucionario": "#F5F3FF",
    "correcto": "#15803D",
    "incorrecto": "#B91C1C",
    "no_verificable": "#B45309"
}

# Identidad visual por nivel de dificultad
ESTILOS_NIVELES = {
    "Básico": {
        "color": "#0369A1",
        "fondo": "#F0F9FF"
    },
    "Intermedio": {
        "color": "#15803D",
        "fondo": "#F0FDF4"
    },
    "Avanzado": {
        "color": "#B45309",
        "fondo": "#FFFBEB"
    }
}

# Orden de presentación de los ejercicios
ORDEN_NIVELES = (
    "Básico",
    "Intermedio",
    "Avanzado"
)

# Configuración de página A4
CONFIGURACION_PAGINA = {
    "ancho_cm": 21.0,
    "alto_cm": 29.7,
    "margen_superior_cm": 1.5,
    "margen_inferior_cm": 1.5,
    "margen_izquierdo_cm": 1.5,
    "margen_derecho_cm": 1.5
}

# Configuración tipográfica
TIPOGRAFIA = {
    "titulo": 18,
    "subtitulo": 13,
    "encabezado": 11,
    "texto": 11,
    "nota": 9,
    "pie_pagina": 8
}

# Configuración de las cuadrículas
CONFIGURACION_CUADRICULA = {
    "tamano_celda_cm": 0.5,
    "grosor_linea": 0.35,
    "filas_minimas": 2,
    "filas_maximas": 20
}

# Cantidad predeterminada de filas por nivel
FILAS_POR_NIVEL = {
    "Básico": 6,
    "Intermedio": 8,
    "Avanzado": 10
}

# Textos comunes de los documentos
TITULO_FICHA = "FICHA DE PRÁCTICA MATEMÁTICA"

TITULO_SOLUCIONARIO = "SOLUCIONARIO"

INSTRUCCION_GENERAL = (
    "Lee atentamente cada ejercicio y desarrolla "
    "el procedimiento matemático correspondiente."
)

CONSEJO_ESTUDIANTE = (
    "Organiza tus procedimientos y comprueba "
    "tus resultados."
)

NOTA_VERIFICACION = (
    "La verificación automática complementa, "
    "pero no sustituye, la revisión matemática "
    "y pedagógica de los ejercicios."
)

PIE_PAGINA = "GenEjec-IA | Material educativo"
