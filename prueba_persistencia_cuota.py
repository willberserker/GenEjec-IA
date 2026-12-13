
import sys

from control_cuota_global import (
    reservar_solicitud_global,
    obtener_estado_cuota
)


modo = sys.argv[1] if len(sys.argv) > 1 else "consultar"

print("PRUEBA DE PERSISTENCIA DE CUOTA GLOBAL")
print("-" * 45)

if modo == "registrar":

    permitido, mensaje = reservar_solicitud_global()

    assert permitido, mensaje

    print("Solicitud simulada registrada correctamente.")

elif modo == "consultar":

    print("Consultando registros almacenados.")

else:

    raise ValueError("Modo de prueba no válido.")


cuota = obtener_estado_cuota()

print("Solicitudes del día:", cuota["solicitudes_dia"])
print("Solicitudes del minuto:", cuota["solicitudes_minuto"])
print("Disponibles hoy:", cuota["disponibles_dia"])
print("Disponibles por minuto:", cuota["disponibles_minuto"])

print("-" * 45)
print("Prueba finalizada.")
