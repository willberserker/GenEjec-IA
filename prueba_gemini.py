import streamlit as st
from google import genai

# Leer la clave privada
clave = st.secrets["GEMINI_API_KEY"]

# Crear la conexión con Gemini
cliente = genai.Client(api_key=clave)

# Enviar una pregunta matemática
respuesta = cliente.models.generate_content(
    model="gemini-3.1-flash-lite",
    contents="Resuelve 5x + 5 = 25 paso a paso."
)

# Mostrar la respuesta
print(respuesta.text)
