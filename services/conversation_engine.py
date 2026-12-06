"""
Motor de Conversación ANNIE - Arquitectura Modular
Con validadores separados por sesión
OPTIMIZADO PARA VOZ - Sin emojis ni símbolos
ACTUALIZADO: 2 caminos cerrados cuando usuario dice "no todavía"
ACTUALIZADO: Integración con Random Forest para predicción preventiva
"""
from services.emotion_detector import EmotionDetector
from services.empathy_engine import generar_respuesta_empatica, generar_pregunta_profundizacion, validar_ubicacion_corporal
from services.exercise_manager import ExerciseManager
from services.sentiment_service import analizar_sentimiento
from services.validators.sesion1_validator import Sesion1Validator
from services.validators.sesion2_validator import Sesion2Validator
from services.validators.sesion3_validator import Sesion3Validator
from services.validators.sesion4_validator import Sesion4Validator
from services.validators.sesion5_validator import Sesion5Validator
from services.validators.sesion6_validator import Sesion6Validator
from services.validators.sesion7_validator import Sesion7Validator
from services.validators.sesion8_validator import Sesion8Validator
from services.risk_predictor import get_risk_predictor
from services.feature_extractor import extraer_features_usuario

class ConversationEngine:
    def __init__(self):
        self.emotion_detector = EmotionDetector()
        self.exercise_manager = ExerciseManager()
        self.risk_predictor = get_risk_predictor()

        # Inicializar validadores (uno por sesión) - 8 encuentros
        self.validators = {
            1: Sesion1Validator(self.emotion_detector),
            2: Sesion2Validator(self.emotion_detector),
            3: Sesion3Validator(self.emotion_detector),
            4: Sesion4Validator(self.emotion_detector),
            5: Sesion5Validator(self.emotion_detector),
            6: Sesion6Validator(self.emotion_detector),
            7: Sesion7Validator(self.emotion_detector),
            8: Sesion8Validator(self.emotion_detector),
        }
    
    def procesar_mensaje(self, mensaje, sesion_numero, num_mensaje, contexto=None):
        """
        Procesa un mensaje y genera respuesta según la sesión y momento
        
        Args:
            mensaje: str - Mensaje del usuario
            sesion_numero: int - Número de sesión (1-8)
            num_mensaje: int - Número de mensaje en la sesión (0, 1, 2...)
            contexto: dict - Información adicional (emoción previa, fase, etc.)
        
        Returns:
            dict - {
                'respuesta': str,
                'fase': str,
                'ejercicio_numero': int,
                'sentiment_score': float,
                'risk_level': str,
                'emocion': str
            }
        """
        
        if contexto is None:
            contexto = {}
        
        # DEBUG: Ver qué llega
        print(f"[ENGINE] num_mensaje={num_mensaje}, contexto={contexto}")
        
        # Cargar ejercicios de la sesión
        ejercicios, mensaje_inicial = self._cargar_ejercicios_sesion(sesion_numero)
        
        # ==================== FASE ESPECIAL: ESPERANDO CONFIRMACIÓN ====================
        if contexto.get('ultima_fase') == 'esperando_confirmacion':
            # CAMINO 1: Pregunta sobre ejercicios
            if self._es_pregunta_sobre_ejercicios(mensaje):
                return self._explicar_ejercicios(ejercicios, contexto.get('ultima_emocion'))
            
            # CAMINO 2: Dice que está listo
            elif self.emotion_detector.es_respuesta_afirmativa(mensaje):
                return self._procesar_inicio_ejercicios(ejercicios)
            
            # Fuera de los 2 caminos: redirigir
            else:
                return {
                    'respuesta': "Estoy aquí contigo. Si quieres saber sobre los ejercicios, pregúntame. O cuando estés listo, avísame.",
                    'fase': 'esperando_confirmacion',
                    'ejercicio_numero': 0,
                    'sentiment_score': None,
                    'risk_level': None,
                    'emocion': None
                }
        
        # ==================== FASE ESPECIAL: VALIDACIÓN CORPORAL ====================
        # FIX: Solo aplicar validación corporal ANTES de los ejercicios
        if contexto.get('ultima_fase') == 'validacion' and contexto.get('ultimo_ejercicio', 0) == 0:
            if self.emotion_detector.es_respuesta_afirmativa(mensaje):
                return self._procesar_inicio_ejercicios(ejercicios)
            elif self.emotion_detector.es_respuesta_negativa(mensaje):
                emocion_anterior = contexto.get('ultima_emocion', 'neutro')
                return {
                    'respuesta': f"""Entiendo. No hay prisa.

Sentirse {emocion_anterior} es normal. Los ejercicios que haremos son simples y a tu ritmo.

Si quieres saber más sobre lo que haremos, pregúntame.

O cuando estés listo, solo avísame.""",
                    'fase': 'esperando_confirmacion',
                    'ejercicio_numero': 0,
                    'sentiment_score': None,
                    'risk_level': None,
                    'emocion': emocion_anterior
                }
            elif self._es_pregunta(mensaje):
                return self._responder_pregunta(mensaje, contexto)
            else:
                # Si no es sí/no/pregunta, asumir que quiere empezar
                return self._procesar_inicio_ejercicios(ejercicios)
        
        # Detectar si es una pregunta o confusión (solo después del mensaje inicial)
        if num_mensaje > 0 and contexto.get('ultimo_ejercicio', 0) == 0:
            if self._es_pregunta(mensaje):
                return self._responder_pregunta(mensaje, contexto)
            
            if self._es_confusion(mensaje):
                return self._responder_confusion(mensaje, contexto)
        
        # ==================== MENSAJE 0: INICIO Y ANÁLISIS EMOCIONAL ====================
        if num_mensaje == 0:
            return self._procesar_mensaje_inicial(mensaje, mensaje_inicial)
        
        # ==================== MENSAJE 1: PROFUNDIZACIÓN ====================
        elif num_mensaje == 1:
            return self._procesar_profundizacion(mensaje, contexto)

        # ==================== MENSAJE 2: INTENSIDAD EMOCIONAL (NUEVO) ====================
        elif num_mensaje == 2:
            return self._procesar_intensidad(mensaje, contexto)

        # ==================== MENSAJE 3: PENSAMIENTOS ASOCIADOS (NUEVO) ====================
        elif num_mensaje == 3:
            return self._procesar_pensamientos(mensaje, contexto)

        # ==================== MENSAJE 4: CONFIRMACIÓN E INICIO DE EJERCICIOS ====================
        elif num_mensaje == 4:
            # VALIDAR SI DIJO QUE NO
            if self.emotion_detector.es_respuesta_negativa(mensaje):
                emocion_anterior = contexto.get('ultima_emocion', 'neutro')
                return {
                    'respuesta': f"""Entiendo. No hay prisa.

Sentirse {emocion_anterior} es normal. Los ejercicios que haremos son simples y a tu ritmo.

Si quieres saber más sobre lo que haremos, pregúntame.

O cuando estés listo, solo avísame.""",
                    'fase': 'esperando_confirmacion',
                    'ejercicio_numero': 0,
                    'sentiment_score': None,
                    'risk_level': None,
                    'emocion': emocion_anterior
                }

            # Si dijo que sí, iniciar ejercicios
            return self._procesar_inicio_ejercicios(ejercicios)

        # ==================== MENSAJES 5+: EJERCICIOS Y CIERRE ====================
        elif num_mensaje >= 5:
            # FIX: Si ya completó TOTALMENTE, agradecer sin repetir
            if contexto.get('ultima_fase') == 'completado':
                print(f"[COMPLETADO] Sesión ya finalizada, agradeciendo mensaje adicional")
                return {
                    'respuesta': "De nada. Nos vemos en la próxima sesión.",
                    'fase': 'completado',
                    'ejercicio_numero': 4,
                    'sentiment_score': None,
                    'risk_level': None,
                    'emocion': None
                }

            # Si está en pre-cierre (después del mensaje de empatía), enviar felicitaciones
            if contexto.get('ultima_fase') == 'pre-cierre':
                print(f"[PRE-CIERRE] Enviando mensaje final de felicitaciones")
                return self._procesar_mensaje_final_cierre()

            # Si está en cierre (esperando reflexión), procesar reflexión
            if contexto.get('ultima_fase') == 'cierre':
                print(f"[REFLEXIÓN] Procesando reflexión final")
                return self._procesar_reflexion_final(mensaje)
            
            # CRÍTICO: Usar SIEMPRE el ejercicio guardado en BD
            ejercicio_num = contexto.get('ultimo_ejercicio', 1)
            
            print(f"[EJERCICIO] Procesando ejercicio #{ejercicio_num} (num_mensaje={num_mensaje}, fase={contexto.get('ultima_fase')})")
            
            # Si ya completó los 4 ejercicios, pasar a cierre
            if ejercicio_num > 4:
                print(f"[EJERCICIO] Completados todos los ejercicios, ir a cierre")
                return self._procesar_cierre()
            
            return self._procesar_ejercicio(mensaje, ejercicios, ejercicio_num, sesion_numero)
    
    def _es_pregunta_sobre_ejercicios(self, mensaje):
        """Detecta si pregunta específicamente sobre los ejercicios"""
        mensaje_lower = mensaje.lower().strip()
        
        palabras_ejercicios = [
            'qué haremos', 'que haremos', 'qué vamos a hacer', 'que vamos a hacer',
            'cuéntame más', 'cuentame mas', 'explica', 'dime más', 'dime mas',
            'qué ejercicios', 'que ejercicios', 'cómo es', 'como es',
            'de qué se trata', 'de que se trata'
        ]
        
        return any(palabra in mensaje_lower for palabra in palabras_ejercicios)
    
    def _explicar_ejercicios(self, ejercicios, emocion):
        """Explica brevemente los 4 ejercicios"""
        if not ejercicios:
            return {
                'respuesta': "Los ejercicios están diseñados para ayudarte a manejar mejor tus emociones. ¿Estás listo para empezar?",
                'fase': 'esperando_confirmacion',
                'ejercicio_numero': 0,
                'sentiment_score': None,
                'risk_level': None,
                'emocion': emocion
            }
        
        nombres_ejercicios = [ej['nombre'] for ej in ejercicios]
        
        respuesta = f"""Te cuento. Haremos cuatro ejercicios cortos:

Primero: {nombres_ejercicios[0]}. Conectarás con tu cuerpo.

Segundo: {nombres_ejercicios[1]}. Trabajaremos tu respiración.

Tercero: {nombres_ejercicios[2]}. Identificarás cómo te sientes.

Cuarto: {nombres_ejercicios[3]}. Registrarás lo aprendido.

Son simples, a tu ritmo, y muy efectivos.

¿Estás listo para empezar?"""
        
        return {
            'respuesta': respuesta,
            'fase': 'esperando_confirmacion',
            'ejercicio_numero': 0,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': emocion
        }
    
    def _es_pregunta(self, mensaje):
        """Detecta si el usuario está haciendo una pregunta (MEJORADO)"""
        mensaje_lower = mensaje.lower().strip()
        
        # Frases que NO son preguntas aunque tengan palabras de pregunta
        frases_no_pregunta = [
            'no no no',
            'no hay nada',
            'no tengo nada',
            'nada que preguntar',
            'no quiero preguntar',
            'sin preguntas'
        ]
        
        if any(frase in mensaje_lower for frase in frases_no_pregunta):
            return False
        
        palabras_pregunta = [
            'qué', 'que', 'cómo', 'como', 'por qué', 'porque', 'porqué',
            'cuándo', 'cuando', 'dónde', 'donde', 'cuál', 'cual',
            'escuchas', 'entiendes', 'me oyes', 'puedes', 'podrías'
        ]
        
        tiene_interrogacion = '?' in mensaje
        tiene_palabra_pregunta = any(palabra in mensaje_lower for palabra in palabras_pregunta)
        
        return tiene_interrogacion or tiene_palabra_pregunta
    
    def _es_confusion(self, mensaje):
        """Detecta si el usuario está confundido"""
        mensaje_lower = mensaje.lower().strip()
        
        palabras_confusion = [
            'no entiendo', 'no comprendo', 'confund', 'no sé', 'no se',
            'qué debo', 'cómo hago', 'ayuda', 'explica'
        ]
        
        return any(palabra in mensaje_lower for palabra in palabras_confusion)
    
    def _responder_pregunta(self, mensaje, contexto):
        """Responde preguntas del usuario sin avanzar (MEJORADO CON CONTEXTO)"""
        mensaje_lower = mensaje.lower()
        
        # Si está esperando confirmación, responder y mantener fase
        if contexto.get('ultima_fase') in ['esperando_confirmacion', 'validacion']:
            if 'escuchas' in mensaje_lower or 'me oyes' in mensaje_lower:
                respuesta = "Sí, te escucho perfectamente. Cuando estés listo para empezar, solo avísame."
            elif 'cuánto' in mensaje_lower and ('tiempo' in mensaje_lower or 'demora' in mensaje_lower):
                respuesta = "La sesión completa toma unos diez a quince minutos. Sin prisa. Avísame cuando quieras comenzar."
            elif 'duele' in mensaje_lower or 'dolor' in mensaje_lower:
                respuesta = """Entiendo tu preocupación.

Si tienes dolor físico, te recomiendo consultar con un médico.

Yo estoy aquí para ayudarte con ejercicios emocionales cuando estés listo. 

¿Quieres empezar ahora o prefieres esperar un poco más?"""
            elif 'por qué' in mensaje_lower or 'porque' in mensaje_lower:
                respuesta = """Entiendo tu pregunta.

Los ejercicios que haremos te ayudarán a entender mejor tus emociones y cómo manejarlas.

¿Quieres empezar ahora o tienes otra pregunta?"""
            else:
                respuesta = "Entiendo. Estoy aquí para lo que necesites. Cuando estés listo para los ejercicios, avísame."
            
            return {
                'respuesta': respuesta,
                'fase': contexto.get('ultima_fase', 'esperando_confirmacion'),
                'ejercicio_numero': 0,
                'sentiment_score': None,
                'risk_level': None,
                'emocion': None
            }
        
        # Preguntas durante ejercicios
        if 'escuchas' in mensaje_lower or 'me oyes' in mensaje_lower:
            respuesta = "Sí, te escucho perfectamente. Estoy aquí contigo. ¿Hay algo que no entiendas?"
        elif 'cuánto' in mensaje_lower and ('tiempo' in mensaje_lower or 'demora' in mensaje_lower):
            respuesta = "Esta sesión completa toma unos diez a quince minutos. Vamos a tu ritmo, sin apuros. ¿Continuamos?"
        elif 'puedo' in mensaje_lower and ('pausa' in mensaje_lower or 'pausar' in mensaje_lower):
            respuesta = "Claro, puedes tomarte el tiempo que necesites. Cuando estés listo, simplemente responde y continuamos."
        elif 'duele' in mensaje_lower or 'dolor' in mensaje_lower:
            respuesta = "Si tienes dolor físico, te recomiendo consultar con un profesional de salud. Yo puedo ayudarte con ejercicios emocionales. ¿Continuamos?"
        else:
            respuesta = "Entiendo tu pregunta. ¿Podrías ser más específico para poder ayudarte mejor?"
        
        return {
            'respuesta': respuesta,
            'fase': f"{contexto.get('ultima_fase', 'conversacion')}_pregunta",
            'ejercicio_numero': contexto.get('ultimo_ejercicio', 0),
            'sentiment_score': None,
            'risk_level': None,
            'emocion': None
        }
    
    def _responder_confusion(self, mensaje, contexto):
        """Responde cuando el usuario está confundido"""
        ultimo_ejercicio = contexto.get('ultimo_ejercicio', 0)
        
        # Mapeo de números a palabras
        numeros_texto = {
            1: "primer", 2: "segundo", 3: "tercer", 4: "cuarto"
        }
        ejercicio_texto = numeros_texto.get(ultimo_ejercicio, str(ultimo_ejercicio))
        
        respuesta = f"""Entiendo que puede ser confuso. Déjame explicártelo de otra forma.

Estamos en el {ejercicio_texto} ejercicio. 

¿Qué parte específica no te queda clara? Estoy aquí para ayudarte."""
        
        return {
            'respuesta': respuesta,
            'fase': f"{contexto.get('ultima_fase', 'conversacion')}_confusion",
            'ejercicio_numero': ultimo_ejercicio,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': None
        }
    
    def _cargar_ejercicios_sesion(self, sesion_numero):
        """Carga dinámicamente los ejercicios de la sesión - 8 encuentros"""
        try:
            # Semana 1: Atención (Encuentros 1-2)
            if sesion_numero == 1:
                from exercises.semana1_atencion.sesion1 import obtener_ejercicios, obtener_mensaje_inicial
            elif sesion_numero == 2:
                from exercises.semana1_atencion.sesion2 import obtener_ejercicios, obtener_mensaje_inicial
            # Semana 2: Claridad (Encuentros 3-4)
            elif sesion_numero == 3:
                from exercises.semana2_claridad.sesion3 import obtener_ejercicios, obtener_mensaje_inicial
            elif sesion_numero == 4:
                from exercises.semana2_claridad.sesion4 import obtener_ejercicios, obtener_mensaje_inicial
            # Semana 3: Reparación (Encuentros 5-6)
            elif sesion_numero == 5:
                from exercises.semana3_reparacion.sesion5 import obtener_ejercicios, obtener_mensaje_inicial
            elif sesion_numero == 6:
                from exercises.semana3_reparacion.sesion6 import obtener_ejercicios, obtener_mensaje_inicial
            # Semana 4: Integración (Encuentros 7-8)
            elif sesion_numero == 7:
                from exercises.semana4_integracion.sesion7 import obtener_ejercicios, obtener_mensaje_inicial
            elif sesion_numero == 8:
                from exercises.semana4_integracion.sesion8 import obtener_ejercicios, obtener_mensaje_inicial
            else:
                return [], f"Encuentro {sesion_numero} no disponible aún."
            
            return obtener_ejercicios(), obtener_mensaje_inicial()
        except ImportError as e:
            print(f"[ERROR] Error cargando encuentro {sesion_numero}: {e}")
            return [], f"Encuentro {sesion_numero} no disponible aún."
    
    def _procesar_mensaje_inicial(self, mensaje, mensaje_inicial):
        """Procesa el primer mensaje: análisis emocional COMPLETO"""
        
        # Mensaje especial de inicio
        if mensaje == '__INICIO__':
            respuesta = f"""{mensaje_inicial}

Antes de comenzar, cuéntame: ¿Cómo te sientes hoy?"""
            return {
                'respuesta': respuesta,
                'fase': 'inicio',
                'ejercicio_numero': 0,
                'sentiment_score': None,
                'risk_level': None,
                'emocion': None
            }
        
        # Análisis emocional con SVM
        analisis_svm = analizar_sentimiento(mensaje)
        
        # Detección avanzada con emotion_detector
        emocion_detectada = self.emotion_detector.detectar_emocion(mensaje)
        respuesta_vaga = self.emotion_detector.detectar_respuesta_vaga(mensaje)
        
        # Determinar emoción principal (prioridad: keywords > SVM)
        if emocion_detectada[0]:
            emocion_raw = emocion_detectada[0]
            categoria = emocion_detectada[1]
            
            # FIX: Mapear emociones a categorías que entiende empathy_engine
            if categoria == 'positiva':
                emocion = 'positivo'
            elif categoria == 'negativa':
                emocion = emocion_raw  # tristeza, ansiedad, enojo, miedo se mantienen
            else:
                emocion = emocion_raw
        else:
            emocion = analisis_svm['emocion']
        
        # Manejo de crisis
        if analisis_svm['risk_level'] == 'ALTO':
            respuesta = """Noto que estás pasando por algo muy difícil.

Si necesitas ayuda inmediata:

Línea de prevención del suicidio: 113

Línea de apoyo emocional: cero uno, dos siete tres, ocho cero dos seis.

¿Quieres pausar los ejercicios y solo hablar hoy?"""
            fase = "crisis"
        else:
            # Respuesta empática usando empathy_engine
            respuesta_empatica = generar_respuesta_empatica(emocion)
            pregunta = generar_pregunta_profundizacion(emocion)
            
            respuesta = f"""{respuesta_empatica}

{pregunta}"""
            fase = "empatia"
        
        return {
            'respuesta': respuesta,
            'fase': fase,
            'ejercicio_numero': 0,
            'sentiment_score': analisis_svm['score'],
            'risk_level': analisis_svm['risk_level'],
            'emocion': emocion
        }
    
    def _procesar_profundizacion(self, mensaje, contexto):
        """
        Procesa profundización sobre ubicación corporal
        Después de validar la ubicación, procede a preguntar intensidad
        """

        # NUEVO: Detectar si dijo que no está listo
        if self.emotion_detector.es_respuesta_negativa(mensaje):
            emocion_anterior = contexto.get('ultima_emocion', 'neutro')
            return {
                'respuesta': f"""Entiendo. No hay prisa.

Sentirse {emocion_anterior} es normal. Los ejercicios que haremos son simples y a tu ritmo.

Si quieres saber más sobre lo que haremos, pregúntame.

O cuando estés listo, solo avísame.""",
                'fase': 'esperando_confirmacion',
                'ejercicio_numero': 0,
                'sentiment_score': None,
                'risk_level': None,
                'emocion': emocion_anterior
            }

        # FIX CRÍTICO: Mantener la emoción detectada anteriormente
        emocion_anterior = contexto.get('ultima_emocion', 'neutro')

        # FIX CRÍTICO: Usar validar_ubicacion_corporal() que ya incluye la pregunta de intensidad
        respuesta = validar_ubicacion_corporal(mensaje)

        return {
            'respuesta': respuesta,
            'fase': 'ubicacion',  # Cambio: evitar que el handler de 'validacion' intercepte el flujo
            'ejercicio_numero': 0,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': emocion_anterior  # FIX: Mantener la emoción para que se guarde en BD
        }
    
    def _procesar_inicio_ejercicios(self, ejercicios):
        """Inicia el primer ejercicio"""
        if not ejercicios:
            return {
                'respuesta': "Lo siento, este encuentro aún no está disponible.",
                'fase': 'error',
                'ejercicio_numero': 0,
                'sentiment_score': None,
                'risk_level': None,
                'emocion': None
            }
        
        ej = ejercicios[0]
        respuesta = f"""Perfecto. Empecemos con el primer ejercicio.

Primer ejercicio: {ej['nombre']}

{ej['instrucciones']}

{ej['pregunta_cierre']}"""
        
        return {
            'respuesta': respuesta,
            'fase': 'ejercicio_1',
            'ejercicio_numero': 1,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': None
        }
    
    def _procesar_ejercicio(self, mensaje, ejercicios, ejercicio_num, sesion_numero):
        """Procesa respuesta de ejercicio y avanza al siguiente"""
        
        print(f"[_procesar_ejercicio] Validando ejercicio #{ejercicio_num}, mensaje: '{mensaje[:30]}...'")
        
        # Validar respuesta usando emotion_detector
        es_valida, mensaje_error = self._validar_respuesta_ejercicio(mensaje, ejercicio_num, sesion_numero)
        
        if not es_valida:
            # Pedir mejor respuesta
            print(f"[VALIDACIÓN] Falló ejercicio #{ejercicio_num}: {mensaje_error}")
            return {
                'respuesta': mensaje_error,
                'fase': f'ejercicio_{ejercicio_num}_reintento',
                'ejercicio_numero': ejercicio_num,  # Mantener el mismo número
                'sentiment_score': None,
                'risk_level': None,
                'emocion': None
            }
        
        print(f"[VALIDACIÓN] Pasó ejercicio #{ejercicio_num}")
        
        # Reconocimiento empático según el ejercicio
        reconocimiento = self._generar_reconocimiento_empatico(mensaje, ejercicio_num)
        
        # Mapeo de números a palabras para voz natural
        numeros_palabras = {
            1: "Primer",
            2: "Segundo", 
            3: "Tercer",
            4: "Cuarto"
        }
        
        # Avanzar al siguiente ejercicio
        if ejercicio_num < 4:
            ej = ejercicios[ejercicio_num]  # ejercicios[1] = ejercicio 2
            print(f"[AVANCE] Mostrando ejercicio #{ejercicio_num + 1}")
            
            numero_texto = numeros_palabras.get(ejercicio_num + 1, str(ejercicio_num + 1))
            
            # Incluir reconocimiento empático si existe
            if reconocimiento:
                respuesta = f"""{reconocimiento}

{numero_texto} ejercicio: {ej['nombre']}

{ej['instrucciones']}

{ej['pregunta_cierre']}"""
            else:
                respuesta = f"""Muy bien.

{numero_texto} ejercicio: {ej['nombre']}

{ej['instrucciones']}

{ej['pregunta_cierre']}"""
            
            return {
                'respuesta': respuesta,
                'fase': f'ejercicio_{ejercicio_num + 1}',
                'ejercicio_numero': ejercicio_num + 1,  # Guardar el SIGUIENTE para que BD sepa dónde estamos
                'sentiment_score': None,
                'risk_level': None,
                'emocion': None
            }
        else:
            # Completado todos los ejercicios
            print(f"[COMPLETADO] Todos los ejercicios finalizados")
            return self._procesar_cierre()
    
    def _generar_reconocimiento_empatico(self, mensaje, ejercicio_num):
        """Genera reconocimiento empático según la respuesta del usuario"""
        mensaje_lower = mensaje.lower()

        # Solo para ejercicio 1 (Escaneo corporal)
        if ejercicio_num == 1:
            # Detectar partes del cuerpo mencionadas (reutilizando lógica similar a empathy_engine)
            partes_detectadas = []

            if any(palabra in mensaje_lower for palabra in ['cabeza', 'frente', 'sien']):
                partes_detectadas.append('cabeza')
            if any(palabra in mensaje_lower for palabra in ['pecho', 'corazón', 'corazon']):
                partes_detectadas.append('pecho')
            if any(palabra in mensaje_lower for palabra in ['estómago', 'estomago', 'barriga', 'panza']):
                partes_detectadas.append('estómago')
            if 'hombros' in mensaje_lower or 'hombro' in mensaje_lower:
                partes_detectadas.append('hombros')
            if 'espalda' in mensaje_lower:
                partes_detectadas.append('espalda')
            if any(palabra in mensaje_lower for palabra in ['garganta', 'cuello']):
                partes_detectadas.append('garganta')

            # Generar respuesta dinámica basada en lo detectado
            if not partes_detectadas:
                return "Gracias por identificar dónde lo sientes. Esa consciencia es muy valiosa."

            # Respuestas específicas por parte del cuerpo
            respuestas = {
                'cabeza': "Entiendo, sientes tensión en la cabeza. Eso es muy común cuando hay preocupación o estrés.",
                'pecho': "El pecho carga muchas emociones intensas. Gracias por compartirlo.",
                'estómago': "El estómago es nuestro segundo cerebro emocional. Es normal sentirlo ahí.",
                'hombros': "Los hombros cargan tensión emocional. Como llevar un peso literal.",
                'espalda': "La espalda carga tensión emocional. Como llevar un peso literal.",
                'garganta': "La garganta se cierra cuando hay emociones difíciles de expresar."
            }

            # Si mencionó múltiples partes, usar la primera detectada
            return respuestas.get(partes_detectadas[0], "Gracias por identificar dónde lo sientes. Esa consciencia es muy valiosa.")

        # Para otros ejercicios, reconocimiento genérico
        return ""
    
    def _validar_respuesta_ejercicio(self, mensaje, ejercicio_num, sesion_numero):
        """
        Valida respuesta usando el validador de la sesión correspondiente
        
        Args:
            mensaje: str - Respuesta del usuario
            ejercicio_num: int - Número de ejercicio (1-4)
            sesion_numero: int - Número de sesión (1-8)
            
        Returns:
            tuple: (es_valida: bool, mensaje_error: str o None)
        """
        # Obtener el validador de la sesión
        validator = self.validators.get(sesion_numero)
        
        if validator:
            # Usar el validador específico de la sesión
            return validator.validar(mensaje, ejercicio_num)
        else:
            # Si no hay validador para esta sesión, aceptar cualquier respuesta > 3 caracteres
            print(f"[VALIDACIÓN] No hay validador para encuentro {sesion_numero}")
            if len(mensaje.strip()) < 3:
                return False, "Por favor, intenta dar una respuesta más completa."
            return True, None
    
    def _procesar_cierre(self):
        """Mensaje de empatía antes del cierre final"""
        respuesta = """Reconozco el esfuerzo que has puesto en esta sesión.

Trabajar con nuestras emociones no es fácil, y lo has hecho muy bien.

Tómate un momento para reconocer tu valentía."""

        return {
            'respuesta': respuesta,
            'fase': 'pre-cierre',
            'ejercicio_numero': 4,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': None
        }

    def _procesar_mensaje_final_cierre(self):
        """Mensaje final de felicitaciones y completado de sesión"""
        respuesta = """¡Felicidades! Has completado exitosamente esta sesión.

Has trabajado los cuatro ejercicios de entrenamiento emocional de hoy.

Recuerda: Practica estos ejercicios durante la semana cuando sientas emociones intensas.

Nos vemos en la próxima sesión. ¡Sigue adelante!"""

        return {
            'respuesta': respuesta,
            'fase': 'completado',
            'ejercicio_numero': 4,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': None
        }
    
    def _procesar_reflexion_final(self, mensaje):
        """Procesa reflexión final del usuario"""
        respuesta = """Gracias por compartir tu reflexión.

Has completado exitosamente esta sesión de entrenamiento emocional.

Nos vemos pronto. ¡Sigue practicando!"""

        return {
            'respuesta': respuesta,
            'fase': 'completado',
            'ejercicio_numero': 4,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': None
        }

    def aplicar_prediccion_riesgo(self, user_id, mensaje, sentiment_score, respuesta_base, db):
        """
        Aplica Random Forest para detectar riesgo y ajustar respuesta

        Args:
            user_id: ID del usuario
            mensaje: Mensaje del usuario
            sentiment_score: Score de sentiment
            respuesta_base: Respuesta original generada
            db: Instancia de base de datos

        Returns:
            dict: Respuesta ajustada según nivel de riesgo
        """
        try:
            # Extraer features del usuario
            features = extraer_features_usuario(user_id, mensaje, sentiment_score, db)

            if not features:
                print("[RF] No se pudieron extraer features")
                return respuesta_base

            # Predecir riesgo
            prediccion = self.risk_predictor.predecir_riesgo(features)

            nivel_riesgo = prediccion['nivel_riesgo']
            probabilidad = prediccion['probabilidad_crisis']
            accion = prediccion['accion_recomendada']

            print(f"[RF] Riesgo detectado: {nivel_riesgo} ({probabilidad:.2%}) - Acción: {accion}")

            # Agregar info de predicción a la respuesta
            respuesta_base['rf_risk_level'] = nivel_riesgo
            respuesta_base['rf_probability'] = probabilidad
            respuesta_base['rf_action'] = accion

            # Ajustar respuesta según nivel de riesgo
            if nivel_riesgo == 'CRÍTICO':
                # Intervención urgente
                respuesta_base['respuesta'] = self._generar_respuesta_critica(respuesta_base['respuesta'])
                respuesta_base['alerta_admin'] = True

            elif nivel_riesgo == 'ALTO':
                # Intervención suave
                respuesta_base['respuesta'] = self._agregar_contencion(respuesta_base['respuesta'])
                respuesta_base['alerta_admin'] = True

            elif nivel_riesgo == 'MODERADO':
                # Monitoreo - agregar check-in
                respuesta_base['respuesta'] = self._agregar_checkin(respuesta_base['respuesta'])
                respuesta_base['alerta_admin'] = False

            return respuesta_base

        except Exception as e:
            print(f"[RF] Error en predicción: {e}")
            return respuesta_base

    def _generar_respuesta_critica(self, respuesta_original):
        """Genera respuesta para nivel CRÍTICO"""
        return f"""{respuesta_original}

Nota importante: He notado que puedes estar pasando por un momento muy difícil.

Si necesitas ayuda inmediata:

Línea de prevención del suicidio: 113

Línea de apoyo emocional: cero uno, dos siete tres, ocho cero dos seis.

¿Quieres que pausemos los ejercicios y hablemos?"""

    def _agregar_contencion(self, respuesta_original):
        """Agrega mensaje de contención para nivel ALTO"""
        return f"""{respuesta_original}

He notado que has tenido días difíciles. ¿Cómo te sientes en este momento?

Si necesitas hablar, aquí estoy."""

    def _agregar_checkin(self, respuesta_original):
        """Agrega check-in para nivel MODERADO"""
        return f"""{respuesta_original}

Por cierto, ¿cómo te has sentido estos últimos días?"""

    def _detectar_intensidad(self, mensaje):
        """
        Detecta la intensidad emocional (1-10) del mensaje
        Acepta números o palabras descriptivas

        Returns:
            int: Intensidad de 1 a 10
        """
        mensaje_lower = mensaje.lower().strip()

        # Detectar números directos
        import re
        numeros = re.findall(r'\b(\d+)\b', mensaje)
        if numeros:
            num = int(numeros[0])
            if 1 <= num <= 10:
                return num

        # Detectar números en palabras
        numeros_texto = {
            'uno': 1, 'dos': 2, 'tres': 3, 'cuatro': 4, 'cinco': 5,
            'seis': 6, 'siete': 7, 'ocho': 8, 'nueve': 9, 'diez': 10
        }
        for palabra, valor in numeros_texto.items():
            if palabra in mensaje_lower:
                return valor

        # Detectar descriptores
        if any(palabra in mensaje_lower for palabra in ['muy fuerte', 'intenso', 'insoportable', 'terrible', 'horrible']):
            return 9
        if any(palabra in mensaje_lower for palabra in ['fuerte', 'bastante', 'mucho', 'alto']):
            return 7
        if any(palabra in mensaje_lower for palabra in ['moderado', 'medio', 'regular', 'normal']):
            return 5
        if any(palabra in mensaje_lower for palabra in ['leve', 'poco', 'bajo', 'ligero']):
            return 3
        if any(palabra in mensaje_lower for palabra in ['muy leve', 'casi nada', 'mínimo']):
            return 1

        # Por defecto, asumir moderado
        return 5

    def _procesar_intensidad(self, mensaje, contexto):
        """
        Procesa la intensidad emocional (num_mensaje 2)
        Pregunta por pensamientos asociados
        """
        # Detectar intensidad
        intensidad = self._detectar_intensidad(mensaje)
        emocion = contexto.get('ultima_emocion', 'eso')

        # Generar validación empática según intensidad
        if intensidad >= 8:
            validacion = f"Un {intensidad} es muy intenso. Sé que es difícil cuando te sientes así de fuerte."
        elif intensidad >= 5:
            validacion = f"Un {intensidad} es considerable. Sentirte así te está afectando."
        else:
            validacion = f"Aunque sea un {intensidad}, es importante atender lo que sientes."

        # Pregunta por pensamientos (pregunta abierta, sin opciones)
        respuesta = f"""{validacion}

Cuando sientes {emocion}, ¿qué pensamientos pasan por tu mente?

Puedes tomarte un momento para pensar. No hay respuestas correctas o incorrectas."""

        return {
            'respuesta': respuesta,
            'fase': 'intensidad',
            'ejercicio_numero': 0,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': emocion,
            'intensidad': intensidad  # Guardar para próximo mensaje
        }

    def _detectar_distorsiones_cognitivas(self, pensamiento):
        """
        Detecta patrones de distorsiones cognitivas en el pensamiento

        Returns:
            str: Tipo de distorsión detectada o None
        """
        pensamiento_lower = pensamiento.lower()

        # Catastrofismo
        if any(palabra in pensamiento_lower for palabra in [
            'nunca', 'siempre', 'jamás', 'todo está mal', 'nada funciona',
            'va a ser terrible', 'lo peor', 'desastre', 'horrible'
        ]):
            return 'catastrofismo'

        # Personalización / autoinculpación
        if any(palabra in pensamiento_lower for palabra in [
            'es mi culpa', 'soy un fracaso', 'no valgo', 'no sirvo',
            'soy inútil', 'no puedo', 'soy malo', 'no merezco'
        ]):
            return 'personalizacion'

        # Pensamiento dicotómico (todo o nada)
        if any(palabra in pensamiento_lower for palabra in [
            'todo', 'nada', 'nadie', 'todos', 'siempre', 'nunca'
        ]) and any(palabra in pensamiento_lower for palabra in ['mal', 'bien', 'perfecto', 'terrible']):
            return 'dicotomico'

        # Lectura de mente
        if any(palabra in pensamiento_lower for palabra in [
            'me odian', 'piensan que', 'creen que soy', 'me juzgan',
            'no les importo', 'me ven como'
        ]):
            return 'lectura_mente'

        # Minimización de lo positivo
        if any(palabra in pensamiento_lower for palabra in [
            'pero', 'solo', 'no es suficiente', 'no cuenta', 'da igual'
        ]):
            return 'minimizacion'

        return None

    def _generar_validacion_pensamiento(self, pensamiento, intensidad, emocion):
        """
        Genera validación empática personalizada según pensamiento e intensidad
        """
        distorsion = self._detectar_distorsiones_cognitivas(pensamiento)

        # Validación base según intensidad
        if intensidad >= 8:
            validacion_base = "Gracias por compartir eso conmigo. Sé que es muy difícil cuando sientes eso tan intensamente."
        elif intensidad >= 5:
            validacion_base = "Gracias por compartir. Entiendo que eso te está pesando."
        else:
            validacion_base = "Gracias por confiar en mí y compartir lo que piensas."

        # Validación específica según distorsión
        if distorsion == 'catastrofismo':
            validacion_especifica = """Es normal que cuando nos sentimos mal, veamos todo oscuro y pensemos que nada va a cambiar.

Pero esos pensamientos no son la realidad completa. Son como un lente que nos hace ver las cosas peor de lo que son."""

        elif distorsion == 'personalizacion':
            validacion_especifica = """Es muy doloroso cuando nos juzgamos tan duramente.

Pero quiero que sepas algo importante: tu valor no depende de lo que sientes hoy, ni de tus errores.

Todos merecemos compasión, especialmente de nosotros mismos."""

        elif distorsion == 'dicotomico':
            validacion_especifica = """Entiendo. A veces nuestra mente nos dice que todo es blanco o negro.

Pero la vida tiene muchos matices. No tienes que ser perfecto, solo humano."""

        elif distorsion == 'lectura_mente':
            validacion_especifica = """Es agotador tratar de adivinar qué piensan los demás.

La verdad es que no podemos saber con certeza lo que otros piensan. Y muchas veces, nos equivocamos al asumir."""

        elif distorsion == 'minimizacion':
            validacion_especifica = """Noto que tiendes a minimizar lo bueno que hay en tu vida.

Eso es común cuando estamos pasando por un momento difícil. Pero reconocer lo positivo también es importante."""

        else:
            # Validación genérica empática
            validacion_especifica = f"""Esos pensamientos son parte de cómo tu mente está procesando lo que sientes.

Los ejercicios que haremos te ayudarán a ver las cosas con más claridad y a manejar mejor {emocion}."""

        return validacion_base + "\n\n" + validacion_especifica

    def _procesar_pensamientos(self, mensaje, contexto):
        """
        Procesa los pensamientos asociados (num_mensaje 3)
        Valida empáticamente y pregunta si está listo para ejercicios
        """
        pensamiento = mensaje.strip()
        intensidad = contexto.get('intensidad') or 5  # FIX: Manejar None correctamente
        emocion = contexto.get('ultima_emocion', 'eso')

        # Generar validación empática personalizada
        validacion = self._generar_validacion_pensamiento(pensamiento, intensidad, emocion)

        # Transición a ejercicios
        transicion = """

Ahora vamos a hacer cuatro ejercicios cortos que te ayudarán a:

Entender mejor tus emociones.

Conectar con tu cuerpo.

Aprender a regular lo que sientes cuando es intenso.

Vamos paso a paso, a tu ritmo y sin presión.

¿Te gustaría empezar?"""

        respuesta = validacion + transicion

        return {
            'respuesta': respuesta,
            'fase': 'pensamientos',
            'ejercicio_numero': 0,
            'sentiment_score': None,
            'risk_level': None,
            'emocion': emocion,
            'intensidad': intensidad,
            'pensamiento': pensamiento  # Guardar para BD
        }