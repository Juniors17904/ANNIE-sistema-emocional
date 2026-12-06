"""
Validador Encuentro 6 - Reparación: Controlar reacciones impulsivas
Ejercicios: Recordar reacción - STOP - Simular - Registrar compromiso
OPTIMIZADO PARA VOZ - Validaciones flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion6Validator(BaseValidator):
    """Validador para encuentro 6: Técnica STOP"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas del encuentro 6
        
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
        
        # Ejercicio 1: Recordar reacción impulsiva
        if ejercicio_num == 1:
            # Aceptar si describe una situación
            es_descriptivo = len(mensaje) > 15
            palabras_situacion = ['dije', 'hice', 'respondí', 'reaccioné', 'enojé', 'grité']
            tiene_situacion = any(palabra in mensaje_lower for palabra in palabras_situacion)
            
            if es_descriptivo or tiene_situacion:
                return True, None
            return False, "Cuéntame una situación donde reaccionaste sin pensar."
        
        # Ejercicio 2: Técnica STOP
        if ejercicio_num == 2:
            # Aceptar si menciona elementos de STOP o confirma entendimiento
            palabras_stop = ['stop', 'detener', 'pensar', 'observar', 'proceder', 'pausa', 'si', 'entiendo']
            tiene_concepto = any(palabra in mensaje_lower for palabra in palabras_stop)
            es_descriptivo = len(mensaje) > 10
            
            if tiene_concepto or es_descriptivo:
                return True, None
            return False, "Explica la técnica STOP con tus palabras."
        
        # Ejercicio 3: Simular aplicación
        if ejercicio_num == 3:
            # Aceptar si describe cómo habría reaccionado diferente
            palabras_cambio = ['hubiera', 'habría', 'diferente', 'esperado', 'calmado', 'pensado']
            tiene_reflexion = any(palabra in mensaje_lower for palabra in palabras_cambio)
            es_descriptivo = len(mensaje) > 15
            
            if tiene_reflexion or es_descriptivo:
                return True, None
            return False, "¿Cómo habrías reaccionado diferente con STOP?"
        
        # Ejercicio 4: Registrar compromiso
        if ejercicio_num == 4:
            # Aceptar si tiene estructura de compromiso
            palabras_compromiso = ['próxima', 'vez', 'voy', 'usaré', 'stop', 'detendré']
            tiene_compromiso = any(palabra in mensaje_lower for palabra in palabras_compromiso)
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            es_descriptivo = len(mensaje) > 15
            
            if tiene_compromiso or emocion[0] or es_descriptivo:
                return True, None
            return False, "Completa: La próxima vez que sienta [emoción], voy a usar STOP."
        
        # Por defecto, aceptar
        return True, None