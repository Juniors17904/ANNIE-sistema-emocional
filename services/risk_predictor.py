"""
Predictor de Riesgo con Random Forest
Detecta deterioro emocional progresivo ANTES de crisis
"""
import joblib
import os
import pandas as pd
from datetime import datetime, timedelta

class RiskPredictor:
    def __init__(self):
        """Inicializa el predictor cargando el modelo entrenado"""
        base_dir = os.path.dirname(os.path.dirname(__file__))
        models_dir = os.path.join(base_dir, 'ml_models')

        model_path = os.path.join(models_dir, 'risk_predictor_model.pkl')
        features_path = os.path.join(models_dir, 'model_features.pkl')

        try:
            self.model = joblib.load(model_path)
            self.feature_columns = joblib.load(features_path)
            print(f"[RISK_PREDICTOR] ✅ Modelo cargado desde: {model_path}")
        except Exception as e:
            print(f"[RISK_PREDICTOR] ❌ Error cargando modelo: {e}")
            self.model = None
            self.feature_columns = None

    def predecir_riesgo(self, features_dict):
        """
        Predice el riesgo de crisis basado en features del usuario

        Args:
            features_dict: dict con los features calculados

        Returns:
            dict: {
                'tiene_riesgo': bool,
                'probabilidad_crisis': float (0-1),
                'nivel_riesgo': str ('BAJO', 'MODERADO', 'ALTO', 'CRÍTICO'),
                'accion_recomendada': str
            }
        """
        if self.model is None:
            return {
                'tiene_riesgo': False,
                'probabilidad_crisis': 0.0,
                'nivel_riesgo': 'DESCONOCIDO',
                'accion_recomendada': 'Modelo no disponible'
            }

        try:
            # Preparar features en el orden correcto
            X = pd.DataFrame([features_dict])[self.feature_columns]

            # Predecir
            prediccion = self.model.predict(X)[0]  # 0 = NO CRISIS, 1 = CRISIS
            probabilidad = self.model.predict_proba(X)[0][1]  # Probabilidad de CRISIS

            # Determinar nivel de riesgo
            if probabilidad < 0.3:
                nivel = 'BAJO'
                accion = 'CONTINUAR_NORMAL'
            elif probabilidad < 0.5:
                nivel = 'MODERADO'
                accion = 'MONITOREAR'
            elif probabilidad < 0.7:
                nivel = 'ALTO'
                accion = 'INTERVENIR_SUAVE'
            else:
                nivel = 'CRÍTICO'
                accion = 'INTERVENIR_URGENTE'

            resultado = {
                'tiene_riesgo': prediccion == 1,
                'probabilidad_crisis': float(probabilidad),
                'nivel_riesgo': nivel,
                'accion_recomendada': accion,
                'features_utilizados': features_dict
            }

            print(f"[RISK_PREDICTOR] 🎯 Predicción: {nivel} ({probabilidad:.2%})")

            return resultado

        except Exception as e:
            print(f"[RISK_PREDICTOR] ❌ Error en predicción: {e}")
            return {
                'tiene_riesgo': False,
                'probabilidad_crisis': 0.0,
                'nivel_riesgo': 'ERROR',
                'accion_recomendada': 'Error en predicción'
            }

    def analizar_tendencia(self, user_id, db):
        """
        Analiza la tendencia de los últimos días del usuario

        Args:
            user_id: ID del usuario
            db: instancia de base de datos

        Returns:
            dict: {
                'deterioro_detectado': bool,
                'dias_deterioro': int,
                'mensaje': str
            }
        """
        from database.db import Mensaje
        from datetime import datetime, timedelta

        # Obtener mensajes de los últimos 7 días
        hace_7_dias = datetime.now() - timedelta(days=7)

        mensajes = Mensaje.query.filter(
            Mensaje.user_id == user_id,
            Mensaje.timestamp >= hace_7_dias
        ).order_by(Mensaje.timestamp.asc()).all()

        if len(mensajes) < 3:
            return {
                'deterioro_detectado': False,
                'dias_deterioro': 0,
                'mensaje': 'Datos insuficientes (menos de 3 días)'
            }

        # Analizar sentiment scores
        sentiments = [m.sentiment_score for m in mensajes if m.sentiment_score is not None]

        if len(sentiments) < 3:
            return {
                'deterioro_detectado': False,
                'dias_deterioro': 0,
                'mensaje': 'Datos insuficientes'
            }

        # Detectar deterioro (3 días consecutivos bajando)
        dias_bajando = 0
        for i in range(1, len(sentiments)):
            if sentiments[i] < sentiments[i-1]:
                dias_bajando += 1
            else:
                dias_bajando = 0

        deterioro = dias_bajando >= 2

        return {
            'deterioro_detectado': deterioro,
            'dias_deterioro': dias_bajando,
            'sentiment_actual': sentiments[-1] if sentiments else 0,
            'sentiment_hace_3_dias': sentiments[-4] if len(sentiments) >= 4 else sentiments[0],
            'mensaje': f"Deterioro de {dias_bajando} días" if deterioro else "Sin deterioro detectado"
        }

# Instancia global
_risk_predictor = None

def get_risk_predictor():
    """Obtiene la instancia global del predictor"""
    global _risk_predictor
    if _risk_predictor is None:
        _risk_predictor = RiskPredictor()
    return _risk_predictor
