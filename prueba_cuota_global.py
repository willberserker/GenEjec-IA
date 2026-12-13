
from control_cuota_global import (
    reservar_solicitud_global,
    obtener_estado_global,
    obtener_estado_cuota,
    MAX_SOLICITUDES_MINUTO,
    MAX_SOLICITUDES_DIA
)

import time


estado = obtener_estado_global()

try:

    # Prueba 1: límite por minuto
    print("PRUEBA 1: LIMITE POR MINUTO")
    print("-" * 45)

    for numero in range(1, MAX_SOLICITUDES_MINUTO + 1):

        permitido, mensaje = reservar_solicitud_global()

        assert permitido, mensaje

        print(f"Solicitud {numero}: Permitida")

    permitido, mensaje = reservar_solicitud_global()

    assert not permitido

    print("Solicitud adicional: Bloqueada")
    print(mensaje)
    print("Prueba superada")

    # Prueba 2: recuperación del límite por minuto
    print("\nPRUEBA 2: RECUPERACION DEL LIMITE")
    print("-" * 45)

    with estado["bloqueo"]:
        estado["solicitudes_minuto"].clear()
        estado["solicitudes_minuto"].append(
            time.monotonic() - 61
        )

    permitido, mensaje = reservar_solicitud_global()

    assert permitido, mensaje

    print("Nueva solicitud: Permitida")
    print("Prueba superada")

    # Prueba 3: límite diario
    print("\nPRUEBA 3: LIMITE DIARIO")
    print("-" * 45)

    with estado["bloqueo"]:
        estado["solicitudes_minuto"].clear()
        estado["solicitudes_dia"] = (
            MAX_SOLICITUDES_DIA - 1
        )

    permitido, mensaje = reservar_solicitud_global()

    assert permitido, mensaje

    print("Solicitud 450: Permitida")

    permitido, mensaje = reservar_solicitud_global()

    assert not permitido

    print("Solicitud 451: Bloqueada")
    print(mensaje)
    print("Prueba superada")

    # Prueba 4: comprobar el contador
    print("\nPRUEBA 4: ESTADO DE LA CUOTA")
    print("-" * 45)

    cuota = obtener_estado_cuota()

    assert cuota["solicitudes_dia"] == MAX_SOLICITUDES_DIA
    assert cuota["disponibles_dia"] == 0

    print(cuota)
    print("Prueba superada")

    print("\nTodas las pruebas fueron exitosas.")

finally:

    # Limpiar los datos simulados
    obtener_estado_global.clear()

    print("Estado de prueba restablecido.")
