"""
Validador Encuentro 8 - Integración: Cierre y evaluación final
Ejercicios: Reflexión - Favorito - Aplicar - Compromiso
OPTIMIZADO PARA VOZ - Validaciones MUY flexibles (es el cierre)
"""

from services.validators.base_validator import BaseValidator


class Sesion8Validator(BaseValidator):
    """Validador para encuentro 8: Cierre final"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas del encuentro 8
        
        Args:
            mensaje: str - Respuesta del usuario (puede venir de voz)
            ejercicio_num: int - Número de ejercicio (1-4)
            
        Returns:
            tuple: (es_valida: bool, mensaje_error: str o None)
        """
        mensaje_lower = mensaje.lower().strip()
        
        # Ser EXTREMADAMENTE flexible en el último encuentro
        # Solo rechazar respuestas vacías
        if len(mensaje_lower) < 2:
            return False, "Por favor, comparte tu respuesta."
        
        # Ejercicio 1: Reflexión de 4 semanas
        if ejercicio_num == 1:
            # Aceptar cualquier reflexión personal
            if len(mensaje) > 10:
                return True, None
            return False, "Comparte qué aprendiste en estas semanas."
        
        # Ejercicio 2: Tu ejercicio favorito
        if ejercicio_num == 2:
            # Aceptar si menciona algún ejercicio o técnica
            palabras_ejercicios = ['respiración', 'stop', 'escaneo', 'triángulo', 'por qué', 
                                   'escala', 'intensidad', 'corporal', 'cuatro', 'siete', 'ocho']
            menciona_ejercicio = any(palabra in mensaje_lower for palabra in palabras_ejercicios)
            es_descriptivo = len(mensaje) > 8
            
            if menciona_ejercicio or es_descriptivo:
                return True, None
            return False, "¿Cuál fue tu ejercicio favorito?"
        
        # Ejercicio 3: Aplicar técnica favorita
        if ejercicio_num == 3:
            # Aceptar respuestas sobre cómo se sintió
            respuestas_validas = ['bien', 'mejor', 'útil', 'funciona', 'ayuda', 'si', 'siento']
            tiene_respuesta = any(palabra in mensaje_lower for palabra in respuestas_validas)
            es_descriptivo = len(mensaje) > 5
            
            if tiene_respuesta or es_descriptivo:
                return True, None
            return False, "¿Cómo te fue con tu técnica?"
        
        # Ejercicio 4: Compromiso final
        if ejercicio_num == 4:
            # Aceptar cualquier compromiso personal
            palabras_compromiso = ['voy', 'haré', 'practicaré', 'usaré', 'comprometo', 'seguiré']
            tiene_compromiso = any(palabra in mensaje_lower for palabra in palabras_compromiso)
            es_descriptivo = len(mensaje) > 10
            
            if tiene_compromiso or es_descriptivo:
                return True, None
            return False, "Comparte tu compromiso para seguir practicando."
        
        # Por defecto, aceptar (es el cierre, ser generoso)
        return True, None