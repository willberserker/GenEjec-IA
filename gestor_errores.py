
from google.genai import errors
from pydantic import ValidationError
import httpx


def interpretar_error(error):

    # Errores provenientes de la API de Gemini
    if isinstance(error, errors.APIError):

        codigo = error.code

        if codigo == 429:
            return (
                "warning",
                "Límite de solicitudes alcanzado (429). "
                "Se ha alcanzado un límite de uso del servicio "
                "Gemini. Inténtalo más tarde."
            )

        if codigo == 503:
            return (
                "warning",
                "Servicio de IA temporalmente no disponible (503). "
                "Gemini podría estar experimentando una alta demanda. "
                "Inténtalo nuevamente en unos minutos."
            )

        if codigo in (401, 403):
            return (
                "error",
                "Problema de autenticación o permisos de Gemini. "
                "Comunícate con el equipo de GenEjec IA."
            )

        if codigo == 404:
            return (
                "error",
                "El modelo de inteligencia artificial solicitado "
                "no está disponible. Comunícate con el equipo "
                "de GenEjec IA."
            )

        if codigo == 400:
            return (
                "error",
                "Gemini no pudo procesar la solicitud enviada. "
                "Revisa los datos ingresados o comunícate "
                "con el equipo de GenEjec IA."
            )

        if codigo == 500:
            return (
                "warning",
                "Error interno del servicio Gemini (500). "
                "Inténtalo nuevamente más tarde."
            )

        if codigo == 504:
            return (
                "warning",
                "El servicio Gemini tardó demasiado en responder. "
                "Inténtalo nuevamente."
            )

        return (
            "error",
            f"El servicio Gemini devolvió un error ({codigo}). "
            "Inténtalo más tarde."
        )

    # Errores de tiempo de espera
    if isinstance(error, (httpx.TimeoutException, TimeoutError)):
        return (
            "warning",
            "Se agotó el tiempo de espera de la solicitud. "
            "Inténtalo nuevamente."
        )

    # Errores de conexión
    if isinstance(error, (httpx.NetworkError, ConnectionError)):
        return (
            "warning",
            "No se pudo establecer comunicación con Gemini. "
            "Comprueba la conexión a Internet e inténtalo nuevamente."
        )

    # Errores en la estructura de los ejercicios
    if isinstance(error, ValidationError):
        return (
            "error",
            "Los ejercicios recibidos no cumplen con la estructura "
            "requerida por GenEjec IA. Intenta generar una nueva ficha."
        )

    # Errores inesperados
    return (
        "error",
        "Ocurrió un inconveniente inesperado durante la generación. "
        "Si el problema persiste, comunícate con el equipo de GenEjec IA."
    )
