"""
Validador Base - Clase común para todas las sesiones
"""

class BaseValidator:
    """Clase base para validadores de sesiones"""
    
    def __init__(self, emotion_detector):
        self.emotion_detector = emotion_detector
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuesta de un ejercicio
        
        Returns:
            tuple: (es_valida: bool, mensaje_error: str o None)
        """
        raise NotImplementedError("Cada sesión debe implementar su propio validador")
    
    def _es_respuesta_corta(self, mensaje):
        """Verifica si la respuesta es demasiado corta"""
        return len(mensaje.strip()) < 3
    
    def _contiene_numero(self, mensaje, rango_min=1, rango_max=10):
        """Verifica si el mensaje contiene un número en el rango especificado"""
        import re
        numeros = re.findall(r'\b([1-9]|10)\b', mensaje)
        if numeros:
            num = int(numeros[0])
            return rango_min <= num <= rango_max
        
        # Buscar números en palabras
        palabras_numeros = {
            'uno': 1, 'dos': 2, 'tres': 3, 'cuatro': 4, 'cinco': 5,
            'seis': 6, 'siete': 7, 'ocho': 8, 'nueve': 9, 'diez': 10
        }
        
        mensaje_lower = mensaje.lower()
        for palabra, num in palabras_numeros.items():
            if palabra in mensaje_lower and rango_min <= num <= rango_max:
                return True
        
        return False