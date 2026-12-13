
from datetime import timedelta

from control_cuota_global import (
    obtener_estado_global,
    obtener_estado_cuota,
    obtener_fecha_cuota,
    reservar_solicitud_global,
    MAX_SOLICITUDES_DIA
)


estado = obtener_estado_global()

try:

    print("PRUEBA DE REINICIO DIARIO")
    print("-" * 45)

    # Simular una cuota diaria agotada
    with estado["bloqueo"]:
        estado["solicitudes_dia"] = MAX_SOLICITUDES_DIA
        estado["solicitudes_minuto"].clear()

    permitido, mensaje = reservar_solicitud_global()

    assert not permitido

    print("Cuota diaria agotada: Correcto")

    # Simular que el consumo pertenece al día anterior
    with estado["bloqueo"]:
        estado["fecha"] = (
            obtener_fecha_cuota() - timedelta(days=1)
        )

    cuota = obtener_estado_cuota()

    assert cuota["solicitudes_dia"] == 0
    assert cuota["disponibles_dia"] == MAX_SOLICITUDES_DIA

    print("Reinicio diario: Correcto")
    print(cuota)

    # Comprobar que se permiten nuevas solicitudes
    permitido, mensaje = reservar_solicitud_global()

    assert permitido, mensaje

    cuota = obtener_estado_cuota()

    assert cuota["solicitudes_dia"] == 1
    assert cuota["disponibles_dia"] == MAX_SOLICITUDES_DIA - 1

    print("Nueva solicitud: Permitida")
    print(cuota)

    print("\nTodas las pruebas fueron exitosas.")

finally:

    obtener_estado_global.clear()

    print("Estado de prueba restablecido.")
