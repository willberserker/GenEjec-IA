import time

from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing

import control_cuota_global as cuota_global


ruta_original = cuota_global.RUTA_BASE_DATOS

with TemporaryDirectory() as carpeta_temporal:

    try:

        # Utilizar una base de datos exclusiva para pruebas
        cuota_global.RUTA_BASE_DATOS = (
            Path(carpeta_temporal) / "prueba_cuota.db"
        )

        cuota_global.inicializar_base_datos()

        print("PRUEBA DE REINICIO DIARIO")
        print("-" * 45)

        fecha_actual = cuota_global.obtener_fecha_cuota()
        fecha_anterior = fecha_actual - timedelta(days=1)

        # Simular una cuota diaria agotada
        with closing(
            cuota_global.conectar_base_datos()
        ) as conexion:

            with conexion:

                conexion.executemany(
                    """
                    INSERT INTO solicitudes (fecha, instante)
                    VALUES (?, ?)
                    """,
                    [
                        (
                            fecha_actual.isoformat(),
                            time.time() - 120
                        )
                        for _ in range(
                            cuota_global.MAX_SOLICITUDES_DIA
                        )
                    ]
                )

        permitido, mensaje = (
            cuota_global.reservar_solicitud_global()
        )

        assert not permitido

        print("Cuota diaria agotada: Correcto")

        # Simular que las solicitudes pertenecen al día anterior
        with closing(
            cuota_global.conectar_base_datos()
        ) as conexion:

            with conexion:

                conexion.execute(
                    """
                    UPDATE solicitudes
                    SET fecha = ?
                    """,
                    (fecha_anterior.isoformat(),)
                )

        cuota = cuota_global.obtener_estado_cuota()

        assert cuota["solicitudes_dia"] == 0

        assert cuota["disponibles_dia"] == (
            cuota_global.MAX_SOLICITUDES_DIA
        )

        print("Reinicio diario: Correcto")
        print(cuota)

        # Comprobar que se permiten nuevas solicitudes
        permitido, mensaje = (
            cuota_global.reservar_solicitud_global()
        )

        assert permitido, mensaje

        cuota = cuota_global.obtener_estado_cuota()

        assert cuota["solicitudes_dia"] == 1

        assert cuota["disponibles_dia"] == (
            cuota_global.MAX_SOLICITUDES_DIA - 1
        )

        print("Nueva solicitud: Permitida")
        print(cuota)

        print("\nTodas las pruebas fueron exitosas.")

    finally:

        # Restablecer la ruta original
        cuota_global.RUTA_BASE_DATOS = ruta_original

print("Base de datos temporal eliminada correctamente.")