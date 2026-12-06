"""
Validador Sesión 2 - Intensidad y Regulación
Ejercicios 5-8: Emoción actual, escala intensidad, respiración cuadrada, registro completo
OPTIMIZADO PARA VOZ - Validaciones más flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion2Validator(BaseValidator):
    """Validador para sesión 2: Medir intensidad emocional"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas de ejercicios de sesión 2
        
        Args:
            mensaje: str - Respuesta del usuario (puede venir de voz)
            ejercicio_num: int - Número de ejercicio (1-4)
            
        Returns:
            tuple: (es_valida: bool, mensaje_error: str o None)
        """
        mensaje_lower = mensaje.lower().strip()
        
        # 🔥 VOZ: Ser MUY flexible con respuestas cortas
        # Solo rechazar si es vacío o tiene menos de 2 caracteres
        if len(mensaje_lower) < 2:
            return False, "Por favor, intenta dar una respuesta."
        
        # Ejercicio 1: Identificar emoción actual - debe mencionar una emoción
        if ejercicio_num == 1:
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            if emocion[0]:
                return True, None
            return False, "Intenta identificar una emoción. Por ejemplo: calma, ansiedad, tristeza, alegría."
        
        # Ejercicio 2: Escala de intensidad - debe mencionar un número del 1-10
        if ejercicio_num == 2:
            # 🔥 VOZ: Aceptar SOLO el número, sin necesidad de frase completa
            if self._contiene_numero(mensaje, 1, 10):
                return True, None
            
            # 🔥 VOZ: También aceptar si el mensaje es muy corto pero tiene un dígito
            if len(mensaje) <= 3 and any(char.isdigit() for char in mensaje):
                return True, None
            
            return False, "Indica un número del uno al diez."
        
        # Ejercicio 3: Respiración cuadrada - debe indicar cómo se siente
        if ejercicio_num == 3:
            # 🔥 VOZ: Aceptar respuestas cortas como "bien", "mejor", "igual", "si"
            respuestas_validas = ['bien', 'mejor', 'peor', 'igual', 'si', 'no', 'calma', 'tranquil', 'relaj']
            if any(palabra in mensaje_lower for palabra in respuestas_validas) or len(mensaje) > 5:
                return True, None
            return False, "¿Cómo te sientes? Puedes decir: mejor, igual, más tranquilo."
        
        # Ejercicio 4: Registro completo - debe tener emoción + número + porque
        if ejercicio_num == 4:
            # 🔥 VOZ: Ser MUCHO más flexible - no exigir el formato perfecto
            tiene_porque = any(palabra in mensaje_lower for palabra in ['porque', 'por que', 'ya que', 'debido', 'por'])
            tiene_numero = self._contiene_numero(mensaje, 1, 10)
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            tiene_emocion = emocion[0] is not None
            
            # Aceptar si tiene AL MENOS 2 de las 3 cosas (emoción, número, razón)
            # O si es suficientemente descriptivo (>20 caracteres)
            cumple_requisitos = sum([tiene_emocion, tiene_numero, tiene_porque]) >= 2
            es_descriptivo = len(mensaje) > 20
            
            if cumple_requisitos or es_descriptivo:
                return True, None
            
            return False, "Intenta decir cómo te sientes, con qué intensidad y por qué. Por ejemplo: Me siento ansioso intensidad siete porque tengo examen."
        
        # Por defecto, aceptar
        return True, None