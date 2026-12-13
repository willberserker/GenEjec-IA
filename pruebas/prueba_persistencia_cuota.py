import sys
import subprocess

from pathlib import Path
from tempfile import TemporaryDirectory

import control_cuota_global as cuota_global


def ejecutar_prueba():

    print("PRUEBA DE PERSISTENCIA DE CUOTA GLOBAL")
    print("-" * 45)

    with TemporaryDirectory() as carpeta_temporal:

        ruta_temporal = (
            Path(carpeta_temporal) / "prueba_persistencia.db"
        )

        # Primer proceso: registrar una solicitud simulada
        codigo_registro = """
import sys
from pathlib import Path
import control_cuota_global as cuota_global

cuota_global.RUTA_BASE_DATOS = Path(sys.argv[1])

permitido, mensaje = cuota_global.reservar_solicitud_global()

assert permitido, mensaje

cuota = cuota_global.obtener_estado_cuota()

assert cuota["solicitudes_dia"] == 1

print("Solicitud simulada registrada correctamente.")
print(cuota)
"""

        subprocess.run(
            [
                sys.executable,
                "-c",
                codigo_registro,
                str(ruta_temporal)
            ],
            check=True
        )

        print("\nPrimer proceso finalizado.")
        print("-" * 45)

        # Segundo proceso: recuperar los datos almacenados
        codigo_consulta = """
import sys
from pathlib import Path
import control_cuota_global as cuota_global

cuota_global.RUTA_BASE_DATOS = Path(sys.argv[1])

cuota = cuota_global.obtener_estado_cuota()

assert cuota["solicitudes_dia"] == 1

assert cuota["disponibles_dia"] == (
    cuota_global.MAX_SOLICITUDES_DIA - 1
)

print("Registro recuperado correctamente.")
print(cuota)
"""

        subprocess.run(
            [
                sys.executable,
                "-c",
                codigo_consulta,
                str(ruta_temporal)
            ],
            check=True
        )

        print("\nSegundo proceso finalizado.")
        print("-" * 45)

        print("Persistencia de SQLite: Correcta.")
        print("Todas las pruebas fueron exitosas.")

    print("Base de datos temporal eliminada correctamente.")


if __name__ == "__main__":
    ejecutar_prueba()