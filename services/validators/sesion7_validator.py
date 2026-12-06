"""
Validador Encuentro 7 - Integración: Aplicar 3 habilidades
Ejercicios: Situación - Atención - Claridad - Reparación
OPTIMIZADO PARA VOZ - Validaciones flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion7Validator(BaseValidator):
    """Validador para encuentro 7: Integración de habilidades"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas del encuentro 7
        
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
        
        # Ejercicio 1: Situación reciente compleja
        if ejercicio_num == 1:
            # Aceptar si describe una situación
            es_descriptivo = len(mensaje) > 15
            palabras_situacion = ['pasó', 'sucedió', 'tuve', 'fue', 'conflicto', 'problema']
            tiene_situacion = any(palabra in mensaje_lower for palabra in palabras_situacion)
            
            if es_descriptivo or tiene_situacion:
                return True, None
            return False, "Cuéntame una situación compleja reciente."
        
        # Ejercicio 2: Atención - Identificar emoción
        if ejercicio_num == 2:
            # Aceptar si menciona emociones o partes del cuerpo
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            ubicacion = self.emotion_detector.detectar_ubicacion_corporal(mensaje)
            es_descriptivo = len(mensaje) > 10
            
            if emocion[0] or ubicacion or es_descriptivo:
                return True, None
            return False, "¿Qué emociones sentiste? ¿Dónde en tu cuerpo?"
        
        # Ejercicio 3: Claridad - Analizar pensamientos
        if ejercicio_num == 3:
            # Aceptar si reflexiona sobre pensamientos
            palabras_claridad = ['pensé', 'pensaba', 'creí', 'interpretación', 'hecho', 'porque']
            tiene_reflexion = any(palabra in mensaje_lower for palabra in palabras_claridad)
            es_descriptivo = len(mensaje) > 15
            
            if tiene_reflexion or es_descriptivo:
                return True, None
            return False, "¿Qué pensabas? ¿Era un hecho o interpretación?"
        
        # Ejercicio 4: Reparación - Elegir estrategia
        if ejercicio_num == 4:
            # Aceptar si menciona estrategias o aprendizajes
            palabras_reparacion = ['respiración', 'stop', 'calmar', 'pausa', 'aprendí', 'haría', 'estrategia']
            tiene_estrategia = any(palabra in mensaje_lower for palabra in palabras_reparacion)
            es_descriptivo = len(mensaje) > 15
            
            if tiene_estrategia or es_descriptivo:
                return True, None
            return False, "¿Qué estrategia usarías? ¿Qué aprendiste?"
        
        # Por defecto, aceptar
        return True, None