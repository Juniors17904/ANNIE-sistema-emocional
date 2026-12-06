"""
Servicio de Análisis de Sentimientos usando SVM
Reemplaza BERT por modelo SVM más ligero y rápido
"""
import pickle
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

# Cargar modelo SVM entrenado
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'sentiment_svm_model.pkl')

try:
    with open(MODEL_PATH, 'rb') as f:
        modelo_data = pickle.load(f)
        svm_model = modelo_data['model']
        vectorizer = modelo_data['vectorizer']
    print("✅ Modelo SVM cargado correctamente")
except Exception as e:
    print(f"❌ Error cargando modelo SVM: {e}")
    svm_model = None
    vectorizer = None

# Palabras de CRISIS REAL (riesgo alto)
CRISIS_KEYWORDS = [
    'suicidio', 'suicidar', 'matarme', 'morir', 'muerte',
    'acabar con todo', 'no quiero vivir', 'mejor muerto',
    'terminar con mi vida', 'quitarme la vida', 'desaparecer para siempre',
    'lastimar', 'cortarme', 'hacerme daño'
]

# Diccionario simple de emociones (fallback si SVM falla)
EMOCIONES_KEYWORDS = {
    'tristeza': [
        'triste', 'tristeza', 'deprimido', 'deprimida', 'depre',
        'solo', 'sola', 'melancólico', 'desanimado', 'bajo'
    ],
    'ansiedad': [
        'ansioso', 'ansiosa', 'ansiedad', 'nervioso', 'nerviosa',
        'preocupado', 'preocupada', 'inquieto', 'pánico'
    ],
    'enojo': [
        'enojado', 'enojada', 'enojo', 'furioso', 'frustrado',
        'molesto', 'irritado', 'rabia', 'ira'
    ],
    'miedo': [
        'miedo', 'asustado', 'aterrado', 'terror',
        'inseguro', 'temeroso', 'vulnerable'
    ],
    'positivo': [
        'bien', 'feliz', 'contento', 'alegre', 'tranquilo',
        'calmado', 'relajado', 'genial', 'excelente'
    ]
}


def detectar_emocion_con_keywords(texto):
    """
    Detecta emoción usando keywords (fallback)
    """
    texto_lower = texto.lower()
    
    for emocion, keywords in EMOCIONES_KEYWORDS.items():
        for keyword in keywords:
            if keyword in texto_lower:
                return emocion
    
    return 'neutro'


def analizar_sentimiento(texto):
    """
    Analiza sentimiento usando SVM
    
    Returns:
        {
            'score': float (0-1),
            'risk_level': str (ALTO/MEDIO/BAJO),
            'emocion': str (tristeza, ansiedad, etc.),
            'razon': str
        }
    """
    texto_lower = texto.lower()
    
    # 1. VERIFICAR CRISIS REAL (prioridad máxima)
    for keyword in CRISIS_KEYWORDS:
        if keyword in texto_lower:
            return {
                'score': 0.0,
                'risk_level': 'ALTO',
                'emocion': 'crisis',
                'razon': f'Detectada palabra de crisis: "{keyword}"'
            }
    
    # 2. DETECTAR EMOCIÓN CON SVM
    if svm_model and vectorizer:
        try:
            # Vectorizar texto
            texto_vectorizado = vectorizer.transform([texto])
            
            # Predecir
            prediccion = svm_model.predict(texto_vectorizado)[0]
            probabilidades = svm_model.predict_proba(texto_vectorizado)[0]
            
            # Mapeo de predicción numérica a emoción
            # Asumiendo: 0=negativo, 1=neutral, 2=positivo
            if prediccion == 0:
                emocion = detectar_emocion_con_keywords(texto)
                if emocion == 'neutro':
                    emocion = 'tristeza'  # Default para negativo
                score = probabilidades[0]
            elif prediccion == 2:
                emocion = 'positivo'
                score = probabilidades[2]
            else:
                emocion = 'neutro'
                score = probabilidades[1]
        
        except Exception as e:
            print(f"❌ Error en SVM, usando fallback: {e}")
            emocion = detectar_emocion_con_keywords(texto)
            score = 0.5
    else:
        # Fallback a keywords
        emocion = detectar_emocion_con_keywords(texto)
        score = 0.5
    
    # 3. CLASIFICAR RIESGO
    if emocion == 'positivo':
        risk_level = 'BAJO'
        razon = 'Emoción positiva detectada'
    elif emocion in ['tristeza', 'miedo']:
        risk_level = 'MEDIO'
        razon = f'Emoción negativa: {emocion}'
    elif emocion in ['ansiedad', 'enojo']:
        risk_level = 'MEDIO'
        razon = f'Emoción intensa: {emocion}'
    else:
        risk_level = 'BAJO'
        razon = f'Estado emocional: {emocion}'
    
    return {
        'score': score,
        'risk_level': risk_level,
        'emocion': emocion,
        'razon': razon
    }