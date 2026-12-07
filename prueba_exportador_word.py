from modelos import Ejercicio, FichaEjercicios
from exportador_word import exportar_word
from docx import Document
from pathlib import Path


# Crear una ficha de prueba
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


# Generar el documento Word en memoria
archivo = exportar_word(ficha)


# Guardar el documento de prueba
ruta = Path("ficha_prueba.docx")
ruta.write_bytes(archivo.getvalue())


# Abrir y comprobar el documento generado
documento = Document(ruta)

parrafos = [
    parrafo.text
    for parrafo in documento.paragraphs
]


# Comprobaciones automáticas
assert ruta.exists()
assert ruta.stat().st_size > 0
assert ficha.titulo in parrafos
assert f"Grado: {ficha.grado}" in parrafos
assert f"Tema: {ficha.tema}" in parrafos


# Mostrar los resultados
print("PRUEBA DEL EXPORTADOR WORD")
print("-" * 40)

print("Archivo generado:", ruta.name)
print("Tamaño del archivo:", ruta.stat().st_size, "bytes")

print("\nCONTENIDO DEL DOCUMENTO")

for parrafo in parrafos:
    print(parrafo)

print("\nTodas las comprobaciones fueron exitosas.")
print("Prueba del exportador Word completada correctamente.")