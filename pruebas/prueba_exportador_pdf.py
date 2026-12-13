
from pathlib import Path

from modelos import Ejercicio, FichaEjercicios
from exportador_pdf import exportar_pdf


ficha = FichaEjercicios(
    titulo="Ficha de prueba matemática",
    grado="3.° de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado="Resuelve la ecuación: $2x + 8 = 20$.",
            expresion_matematica="2*x + 8 = 20",
            procedimiento=[
                "Restamos 8 en ambos miembros.",
                "$2x = 12$",
                "$x = 6$"
            ],
            respuesta_final="x = 6"
        )
    ]
)


contenido = exportar_pdf(ficha)

archivo = Path("ficha_prueba.pdf")

archivo.write_bytes(contenido)


print("PRUEBA DEL EXPORTADOR PDF")
print("-" * 40)

print("Archivo generado:", archivo.name)
print("Tamaño del archivo:", archivo.stat().st_size, "bytes")


assert archivo.exists()
assert archivo.stat().st_size > 0
assert contenido.startswith(b"%PDF-")
assert contenido.rstrip().endswith(b"%%EOF")


print("\nTodas las comprobaciones fueron exitosas.")
print("Prueba del exportador PDF completada correctamente.")
