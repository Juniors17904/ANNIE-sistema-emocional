import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Base de datos
    DATABASE_PATH = 'pacientes.db'
    
    # API Keys (las configuraremos después)
    LLAMA_API_KEY = os.getenv('LLAMA_API_KEY', '')
    
    # Configuración de sesiones
    DURACION_SESION_MIN = 5
    SESIONES_POR_SEMANA = 3
    TOTAL_SEMANAS = 4
    
    # Rutas de modelos
    RANDOM_FOREST_MODEL = 'random_forest_model.pkl'