
from typing import Literal, Optional
from pydantic import BaseModel, Field


class Ejercicio(BaseModel):
    numero: int = Field(ge=1)
    nivel: Literal["Básico", "Intermedio", "Avanzado"]
    tipo: Literal["Abstracto", "Contextualizado"]
    enunciado: str = Field(min_length=1)
    expresion_matematica: Optional[str] = None
    procedimiento: list[str] = Field(min_length=1)
    respuesta_final: str = Field(min_length=1)


class FichaEjercicios(BaseModel):
    titulo: str = Field(min_length=1)
    grado: str = Field(min_length=1)
    tema: str = Field(min_length=1)
    ejercicios: list[Ejercicio] = Field(min_length=1)
