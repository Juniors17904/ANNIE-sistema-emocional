import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer

class SentimentAnalyzer:
    def __init__(self):
        print("🔄 Cargando modelo SVM...")
        model_path = os.path.join(os.path.dirname(__file__), 'sentiment_svm_model.pkl')
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"❌ Modelo no encontrado en {model_path}")
        
        # Cargar modelo y vectorizador
        data = joblib.load(model_path)
        self.model = data['model']
        self.vectorizer = data['vectorizer']
        print("✅ SVM cargado")
    
    def analizar(self, texto):
        """
        Analiza el sentimiento del texto usando SVM
        Retorna: {'sentimiento': 'positivo/negativo/neutro', 'confianza': 0.95}
        """
        # Vectorizar texto
        X = self.vectorizer.transform([texto])
        
        # Predecir
        sentimiento = self.model.predict(X)[0]
        
        # Obtener probabilidades (confianza)
        probas = self.model.predict_proba(X)[0]
        confianza = max(probas)
        
        return {
            'sentimiento': sentimiento,
            'confianza': round(confianza, 2),
            'detalle': f'{sentimiento} ({int(confianza*100)}%)'
        }