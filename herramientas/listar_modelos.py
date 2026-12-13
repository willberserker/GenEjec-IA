
import streamlit as st
from google import genai

# Conectar con nuestra clave API
cliente = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

# Consultar los modelos disponibles
for modelo in cliente.models.list():
    if "generateContent" in (modelo.supported_actions or []):
        print(modelo.name)
