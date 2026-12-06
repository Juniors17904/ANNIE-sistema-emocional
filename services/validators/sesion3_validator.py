"""
Validador Encuentro 3 - Claridad: Relacionar pensamiento y emoción
Ejercicios: Identificar emoción - Triángulo SPE - Respiración - Reflexión
OPTIMIZADO PARA VOZ - Validaciones flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion3Validator(BaseValidator):
    """Validador para encuentro 3: Pensamientos y emociones"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas del encuentro 3
        
        Args:
            mensaje: str - Respuesta del usuario (puede venir de voz)
            ejercicio_num: int - Número de ejercicio (1-4)
            
        Returns:
            tuple: (es_valida: bool, mensaje_error: str o None)
        """
        mensaje_lower = mensaje.lower().strip()
        
        # Ser MUY flexible - solo rechazar vacíos
        if len(mensaje_lower) < 2:
            return False, "Por favor, intenta dar una respuesta."
        
        # Ejercicio 1: Identificar emoción actual
        if ejercicio_num == 1:
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            if emocion[0]:
                return True, None
            return False, "Intenta identificar una emoción. Por ejemplo: calma, ansiedad, alegría, tristeza."
        
        # Ejercicio 2: Triángulo situación-pensamiento-emoción
        if ejercicio_num == 2:
            # Aceptar si tiene palabras clave o es descriptivo
            palabras_clave = ['situación', 'pensé', 'sentí', 'pasó', 'pensamiento', 'emoción']
            tiene_palabras = any(palabra in mensaje_lower for palabra in palabras_clave)
            es_descriptivo = len(mensaje) > 20
            
            if tiene_palabras or es_descriptivo:
                return True, None
            return False, "Cuéntame qué pasó, qué pensaste, y qué sentiste."
        
        # Ejercicio 3: Respiración consciente
        if ejercicio_num == 3:
            # Aceptar respuestas cortas como "bien", "mejor", "tranquilo"
            respuestas_validas = ['bien', 'mejor', 'peor', 'igual', 'si', 'no', 'calma', 'tranquil', 'relaj']
            if any(palabra in mensaje_lower for palabra in respuestas_validas) or len(mensaje) > 5:
                return True, None
            return False, "¿Cómo te sientes? Puedes decir: mejor, más tranquilo, igual."
        
        # Ejercicio 4: Reflexión sobre pensamientos
        if ejercicio_num == 4:
            # Aceptar si menciona hecho/interpretación o es reflexivo
            palabras_reflexion = ['hecho', 'interpretación', 'creo', 'pienso', 'podría', 'tal vez', 'quizás']
            tiene_reflexion = any(palabra in mensaje_lower for palabra in palabras_reflexion)
            es_descriptivo = len(mensaje) > 15
            
            if tiene_reflexion or es_descriptivo:
                return True, None
            return False, "Reflexiona: ¿fue un hecho real o tu interpretación?"
        
        # Por defecto, aceptar
        return True, None