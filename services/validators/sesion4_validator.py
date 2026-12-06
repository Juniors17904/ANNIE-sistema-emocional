"""
Validador Encuentro 4 - Claridad: Descubrir causa raíz
Ejercicios: Elegir emoción - 5 Por Qués - Registrar raíz - Respiración
OPTIMIZADO PARA VOZ - Validaciones flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion4Validator(BaseValidator):
    """Validador para encuentro 4: Los 5 Por Qués"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas del encuentro 4
        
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
        
        # Ejercicio 1: Elegir emoción molesta
        if ejercicio_num == 1:
            # Verificar que mencione una situación o emoción
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            es_descriptivo = len(mensaje) > 10
            
            if emocion[0] or es_descriptivo:
                return True, None
            return False, "Cuéntame qué situación te molestó y qué sentiste."
        
        # Ejercicio 2: Los 5 Por Qués
        if ejercicio_num == 2:
            # Aceptar si tiene palabras relacionadas con raíz/causa o es largo
            palabras_reflexion = ['porque', 'por que', 'raíz', 'causa', 'miedo', 'necesito', 'siento', 'profundo']
            tiene_reflexion = any(palabra in mensaje_lower for palabra in palabras_reflexion)
            es_profundo = len(mensaje) > 20
            
            if tiene_reflexion or es_profundo:
                return True, None
            return False, "Cuéntame: ¿Cuál fue la causa más profunda que encontraste?"
        
        # Ejercicio 3: Registrar causa raíz
        if ejercicio_num == 3:
            # Aceptar si tiene estructura superficie/fondo o es descriptivo
            tiene_estructura = any(palabra in mensaje_lower for palabra in ['superficie', 'fondo', 'pero', 'realmente', 'verdad'])
            es_descriptivo = len(mensaje) > 20
            
            if tiene_estructura or es_descriptivo:
                return True, None
            return False, "Completa: En la superficie sentí [emoción], pero en el fondo es porque [causa raíz]."
        
        # Ejercicio 4: Respiración cuadrada
        if ejercicio_num == 4:
            # Aceptar respuestas cortas como "bien", "mejor", "tranquilo"
            respuestas_validas = ['bien', 'mejor', 'peor', 'igual', 'si', 'no', 'calma', 'tranquil', 'relaj', 'paz']
            if any(palabra in mensaje_lower for palabra in respuestas_validas) or len(mensaje) > 5:
                return True, None
            return False, "¿Cómo te sientes ahora?"
        
        # Por defecto, aceptar
        return True, None