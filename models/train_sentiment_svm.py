from sklearn.svm import SVC
from sklearn.feature_extraction.text import TfidfVectorizer
import pickle
import os

# Dataset de entrenamiento en español
textos_entrenamiento = [
    # Negativos
    "me siento muy triste", "estoy deprimido", "tengo ansiedad",
    "me siento solo", "estoy estresado", "tengo miedo",
    "estoy frustrado", "me siento mal", "estoy preocupado",
    "no puedo más", "me duele todo", "quiero llorar",
    "todo me sale mal", "estoy cansado de esto", "me siento perdido",
    
    # Neutros
    "estoy bien", "normal", "nada especial",
    "todo sigue igual", "un día más", "así estoy",
    "regular", "tranquilo", "ahí voy",
    
    # Positivos
    "me siento feliz", "estoy contento", "me siento bien",
    "estoy emocionado", "todo va genial", "me siento increíble",
    "estoy motivado", "me siento fuerte", "estoy agradecido",
    "qué buen día", "me siento optimista", "todo mejora"
]

sentimientos = [
    # Negativos (15)
    'negativo', 'negativo', 'negativo', 'negativo', 'negativo',
    'negativo', 'negativo', 'negativo', 'negativo', 'negativo',
    'negativo', 'negativo', 'negativo', 'negativo', 'negativo',
    
    # Neutros (9)
    'neutro', 'neutro', 'neutro', 'neutro', 'neutro',
    'neutro', 'neutro', 'neutro', 'neutro',
    
    # Positivos (12)
    'positivo', 'positivo', 'positivo', 'positivo', 'positivo',
    'positivo', 'positivo', 'positivo', 'positivo', 'positivo',
    'positivo', 'positivo'
]

print("🔄 Entrenando modelo SVM...")

# Vectorizar textos
vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2))
X = vectorizer.fit_transform(textos_entrenamiento)

# Entrenar SVM
model = SVC(kernel='linear', probability=True, random_state=42)
model.fit(X, sentimientos)

# Guardar modelo con pickle (en lugar de joblib para evitar problemas)
modelo_path = os.path.join(os.path.dirname(__file__), 'sentiment_svm_model.pkl')

with open(modelo_path, 'wb') as f:
    pickle.dump({
        'model': model,
        'vectorizer': vectorizer
    }, f)

print(f"✅ Modelo SVM guardado en: {modelo_path}")
print(f"📊 Precisión en entrenamiento: {model.score(X, sentimientos)*100:.1f}%")

# Probar el modelo
print("\n🧪 Prueba rápida:")
test_texts = ["estoy muy triste", "me siento genial", "estoy normal"]
for text in test_texts:
    X_test = vectorizer.transform([text])
    pred = model.predict(X_test)[0]
    prob = model.predict_proba(X_test)[0]
    print(f"   '{text}' → {pred} (conf: {max(prob)*100:.0f}%)")