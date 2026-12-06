import pickle
import numpy as np
from config import Config

class TMSSClassifier:
    def __init__(self):
        self.model = None
        self.cargar_modelo()
    
    def cargar_modelo(self):
        """Carga el modelo Random Forest entrenado (si existe)"""
        try:
            with open(Config.RANDOM_FOREST_MODEL, 'rb') as f:
                self.model = pickle.load(f)
            print("✅ Modelo Random Forest cargado correctamente")
        except FileNotFoundError:
            print("⚠️ Modelo ML no encontrado. Usando clasificación por puntajes.")
            self.model = None
        except Exception as e:
            print(f"⚠️ Error cargando modelo: {e}. Usando clasificación por puntajes.")
            self.model = None
    
    def clasificar(self, respuestas):
        """
        Clasifica las 24 respuestas del TMMS-24
        respuestas: lista de 24 números (1-5)
        
        Returns:
            dict: {
                'modulo_asignado': int,
                'atencion_puntaje': int,
                'claridad_puntaje': int,
                'reparacion_puntaje': int
            }
        """
        # Calcular puntajes por dimensión (siempre se calculan)
        atencion = sum(respuestas[0:8])
        claridad = sum(respuestas[8:16])
        reparacion = sum(respuestas[16:24])
        
        # Decidir módulo a asignar
        modulo = None
        
        # OPCIÓN 1: Si el modelo ML existe, usarlo
        if self.model is not None:
            try:
                X = np.array(respuestas).reshape(1, -1)
                modulo = self.model.predict(X)[0]
                print(f"✅ Módulo asignado por ML: {modulo}")
            except Exception as e:
                print(f"⚠️ Error al predecir con ML: {e}. Usando regla simple.")
                modulo = None
        
        # OPCIÓN 2: Si no hay modelo o falló, usar regla simple
        if modulo is None:
            # Asignar módulo basado en la dimensión con menor puntaje
            puntajes = {
                1: atencion,    # Módulo 1 = Semana 1: Atención
                2: claridad,    # Módulo 2 = Semana 2: Claridad
                3: reparacion   # Módulo 3 = Semana 3: Reparación
            }
            modulo = min(puntajes, key=puntajes.get)
            print(f"✅ Módulo asignado por regla simple: {modulo}")
        
        return {
            "modulo_asignado": int(modulo),
            "atencion_puntaje": atencion,
            "claridad_puntaje": claridad,
            "reparacion_puntaje": reparacion
        }