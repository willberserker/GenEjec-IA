
from google.genai import errors
import httpx

from gestor_errores import interpretar_error


casos = [
    (
        "Alta demanda de Gemini",
        errors.ServerError(503, {
            "error": {
                "code": 503,
                "message": "High demand",
                "status": "UNAVAILABLE"
            }
        }),
        "warning"
    ),
    (
        "Límite de consultas",
        errors.ClientError(429, {
            "error": {
                "code": 429,
                "message": "Quota exceeded",
                "status": "RESOURCE_EXHAUSTED"
            }
        }),
        "warning"
    ),
    (
        "Problemas de permisos",
        errors.ClientError(403, {
            "error": {
                "code": 403,
                "message": "Permission denied",
                "status": "PERMISSION_DENIED"
            }
        }),
        "error"
    ),
    (
        "Tiempo de espera agotado",
        httpx.ReadTimeout("Tiempo de espera agotado"),
        "warning"
    ),
    (
        "Problemas de conexión",
        httpx.ConnectError("Error de conexión"),
        "warning"
    ),
    (
        "Error inesperado",
        RuntimeError("Error de prueba"),
        "error"
    )
]


print("PRUEBAS DEL GESTOR DE ERRORES")
print("=" * 60)

for nombre, error, nivel_esperado in casos:

    nivel, mensaje = interpretar_error(error)

    print(f"\nCaso: {nombre}")
    print(f"Tipo de aviso: {nivel}")
    print(f"Mensaje: {mensaje}")

    assert nivel == nivel_esperado
    assert mensaje.strip()

    print("Prueba superada")
    print("-" * 60)


print("\nTodas las pruebas se completaron correctamente.")
