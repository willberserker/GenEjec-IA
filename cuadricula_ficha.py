
from estilos_ficha import (
    CONFIGURACION_CUADRICULA,
    FILAS_POR_NIVEL
)


def obtener_filas_cuadricula(
    nivel: str,
    modo: str = "automatico",
    filas_personalizadas: int = 8
) -> int:

    # Validar el nivel de dificultad
    if nivel not in FILAS_POR_NIVEL:
        raise ValueError("Nivel de dificultad no válido.")

    # Validar el modo de cuadrícula
    if modo not in (
        "automatico",
        "personalizado",
        "ninguno"
    ):
        raise ValueError("Modo de cuadrícula no válido.")

    # Sin espacio de desarrollo
    if modo == "ninguno":
        return 0

    # Cuadrícula según el nivel de dificultad
    if modo == "automatico":
        return FILAS_POR_NIVEL[nivel]

    # Límites de la cuadrícula personalizada
    minimo = CONFIGURACION_CUADRICULA["filas_minimas"]
    maximo = CONFIGURACION_CUADRICULA["filas_maximas"]

    if type(filas_personalizadas) is not int:
        raise ValueError(
            "La cantidad de filas debe ser un número entero."
        )

    if not minimo <= filas_personalizadas <= maximo:
        raise ValueError(
            f"La cantidad de filas debe estar "
            f"entre {minimo} y {maximo}."
        )

    return filas_personalizadas
