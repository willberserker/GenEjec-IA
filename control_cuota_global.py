
import sqlite3
import time

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from contextlib import closing


MAX_SOLICITUDES_MINUTO = 12
MAX_SOLICITUDES_DIA = 450

ZONA_HORARIA_CUOTA = "America/Los_Angeles"

RUTA_BASE_DATOS = (
    Path(__file__).resolve().parent
    / "datos"
    / "cuota_global.db"
)


def obtener_fecha_cuota():
    return datetime.now(
        ZoneInfo(ZONA_HORARIA_CUOTA)
    ).date()


def conectar_base_datos():

    RUTA_BASE_DATOS.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    conexion = sqlite3.connect(
        RUTA_BASE_DATOS,
        timeout=10
    )

    return conexion


def inicializar_base_datos():

    with closing(conectar_base_datos()) as conexion:
        with conexion:

            conexion.execute("""
                CREATE TABLE IF NOT EXISTS solicitudes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    instante REAL NOT NULL
                )
            """)

            conexion.execute("""
                CREATE INDEX IF NOT EXISTS idx_fecha
                ON solicitudes(fecha)
            """)

            conexion.execute("""
                CREATE INDEX IF NOT EXISTS idx_instante
                ON solicitudes(instante)
            """)


def contar_solicitudes(conexion, fecha, ahora):

    solicitudes_dia = conexion.execute(
        """
        SELECT COUNT(*)
        FROM solicitudes
        WHERE fecha = ?
        """,
        (fecha,)
    ).fetchone()[0]

    solicitudes_minuto = conexion.execute(
        """
        SELECT COUNT(*)
        FROM solicitudes
        WHERE instante > ?
        """,
        (ahora - 60,)
    ).fetchone()[0]

    return solicitudes_dia, solicitudes_minuto


def reservar_solicitud_global():

    inicializar_base_datos()

    with closing(conectar_base_datos()) as conexion:
        with conexion:

            conexion.execute("BEGIN IMMEDIATE")

            fecha = obtener_fecha_cuota().isoformat()
            ahora = time.time()

            dia, minuto = contar_solicitudes(
                conexion,
                fecha,
                ahora
            )

            if dia >= MAX_SOLICITUDES_DIA:
                return (
                    False,
                    "Se ha alcanzado el límite diario de "
                    "generaciones de GenEjec-IA. "
                    "Inténtalo nuevamente cuando se "
                    "restablezca la cuota."
                )

            if minuto >= MAX_SOLICITUDES_MINUTO:
                return (
                    False,
                    "GenEjec-IA está recibiendo muchas "
                    "solicitudes. Espera unos segundos "
                    "e inténtalo nuevamente."
                )

            conexion.execute(
                """
                INSERT INTO solicitudes (fecha, instante)
                VALUES (?, ?)
                """,
                (fecha, ahora)
            )

            return True, ""


def obtener_estado_cuota():

    inicializar_base_datos()

    with closing(conectar_base_datos()) as conexion:

        fecha = obtener_fecha_cuota().isoformat()
        ahora = time.time()

        dia, minuto = contar_solicitudes(
            conexion,
            fecha,
            ahora
        )

        return {
            "solicitudes_dia": dia,
            "solicitudes_minuto": minuto,
            "disponibles_dia": max(
                0,
                MAX_SOLICITUDES_DIA - dia
            ),
            "disponibles_minuto": max(
                0,
                MAX_SOLICITUDES_MINUTO - minuto
            )
        }
