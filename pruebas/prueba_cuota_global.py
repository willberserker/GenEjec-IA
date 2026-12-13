import time

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from contextlib import closing

import control_cuota_global as cuota


def ejecutar_pruebas():

    # Crear una base de datos temporal e independiente
    with TemporaryDirectory() as carpeta_temporal:

        ruta_temporal = (
            Path(carpeta_temporal) / "cuota_prueba.db"
        )

        # Sustituir temporalmente la ruta de la base de datos
        with patch.object(
            cuota,
            "RUTA_BASE_DATOS",
            ruta_temporal
        ):

            # PRUEBA 1: límite por minuto
            print("PRUEBA 1: LIMITE POR MINUTO")
            print("-" * 45)

            for numero in range(
                1,
                cuota.MAX_SOLICITUDES_MINUTO + 1
            ):

                permitido, mensaje = (
                    cuota.reservar_solicitud_global()
                )

                assert permitido, mensaje

                print(f"Solicitud {numero}: Permitida")

            permitido, mensaje = (
                cuota.reservar_solicitud_global()
            )

            assert not permitido

            print("Solicitud adicional: Bloqueada")
            print(mensaje)
            print("Prueba superada")

            # PRUEBA 2: recuperación del límite por minuto
            print("\nPRUEBA 2: RECUPERACION DEL LIMITE")
            print("-" * 45)

            with closing(
                cuota.conectar_base_datos()
            ) as conexion:

                with conexion:

                    conexion.execute(
                        """
                        UPDATE solicitudes
                        SET instante = ?
                        """,
                        (time.time() - 61,)
                    )

            permitido, mensaje = (
                cuota.reservar_solicitud_global()
            )

            assert permitido, mensaje

            print("Nueva solicitud: Permitida")
            print("Prueba superada")

            # PRUEBA 3: límite diario
            print("\nPRUEBA 3: LIMITE DIARIO")
            print("-" * 45)

            fecha = cuota.obtener_fecha_cuota().isoformat()

            instante_anterior = time.time() - 120

            with closing(
                cuota.conectar_base_datos()
            ) as conexion:

                with conexion:

                    conexion.execute(
                        "DELETE FROM solicitudes"
                    )

                    conexion.executemany(
                        """
                        INSERT INTO solicitudes
                        (fecha, instante)
                        VALUES (?, ?)
                        """,
                        [
                            (fecha, instante_anterior)
                            for _ in range(
                                cuota.MAX_SOLICITUDES_DIA - 1
                            )
                        ]
                    )

            permitido, mensaje = (
                cuota.reservar_solicitud_global()
            )

            assert permitido, mensaje

            print(
                f"Solicitud {cuota.MAX_SOLICITUDES_DIA}: "
                "Permitida"
            )

            permitido, mensaje = (
                cuota.reservar_solicitud_global()
            )

            assert not permitido

            print(
                f"Solicitud {cuota.MAX_SOLICITUDES_DIA + 1}: "
                "Bloqueada"
            )

            print(mensaje)
            print("Prueba superada")

            # PRUEBA 4: comprobar el contador
            print("\nPRUEBA 4: ESTADO DE LA CUOTA")
            print("-" * 45)

            estado = cuota.obtener_estado_cuota()

            assert (
                estado["solicitudes_dia"]
                == cuota.MAX_SOLICITUDES_DIA
            )

            assert estado["disponibles_dia"] == 0
            assert estado["solicitudes_minuto"] == 1

            print(estado)
            print("Prueba superada")

            print("\nTodas las pruebas fueron exitosas.")

    print("Base de datos temporal eliminada correctamente.")


if __name__ == "__main__":
    ejecutar_pruebas()