"""
Validador Encuentro 5 - Reparación: Calmar emociones intensas
Ejercicios: Emoción difícil - Respiración 4-7-8 - Comparar intensidad - Registrar
OPTIMIZADO PARA VOZ - Validaciones flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion5Validator(BaseValidator):
    """Validador para encuentro 5: Respiración 4-7-8"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas del encuentro 5
        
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
        
        # Ejercicio 1: Identificar emoción difícil
        if ejercicio_num == 1:
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            if emocion[0]:
                return True, None
            return False, "Identifica una emoción difícil que estés sintiendo."
        
        # Ejercicio 2: Respiración 4-7-8
        if ejercicio_num == 2:
            # Aceptar respuestas cortas sobre cómo se siente
            respuestas_validas = ['bien', 'mejor', 'peor', 'igual', 'si', 'no', 'calma', 'tranquil', 'relaj', 'paz', 'suave']
            if any(palabra in mensaje_lower for palabra in respuestas_validas) or len(mensaje) > 5:
                return True, None
            return False, "¿Cómo te sientes después de respirar?"
        
        # Ejercicio 3: Comparar intensidad
        if ejercicio_num == 3:
            # Aceptar si menciona números o palabras de intensidad
            tiene_numero = self._contiene_numero(mensaje, 1, 10)
            palabras_intensidad = ['antes', 'ahora', 'bajo', 'subió', 'igual', 'menos', 'más']
            tiene_comparacion = any(palabra in mensaje_lower for palabra in palabras_intensidad)
            
            if tiene_numero or tiene_comparacion or len(mensaje) > 10:
                return True, None
            return False, "Dime qué intensidad tenía antes y ahora."
        
        # Ejercicio 4: Registrar el cambio
        if ejercicio_num == 4:
            # Aceptar si tiene estructura o es descriptivo
            tiene_estructura = any(palabra in mensaje_lower for palabra in ['sentí', 'intensidad', 'bajo', 'bajó', 'después'])
            tiene_numeros = self._contiene_numero(mensaje, 1, 10)
            es_descriptivo = len(mensaje) > 15
            
            if tiene_estructura or tiene_numeros or es_descriptivo:
                return True, None
            return False, "Completa: Sentí [emoción] con intensidad [antes], después bajó a [después]."
        
        # Por defecto, aceptar
        return True, None