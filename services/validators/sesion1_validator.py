"""
Validador Sesión 1 - Atención Emocional Básica
Ejercicios 1-4: Escaneo corporal, respiración, nombrar emoción, diario
OPTIMIZADO PARA VOZ - Validaciones más flexibles
"""

from services.validators.base_validator import BaseValidator


class Sesion1Validator(BaseValidator):
    """Validador para sesión 1: Identificar emociones y ubicación corporal"""
    
    def validar(self, mensaje, ejercicio_num):
        """
        Valida respuestas de ejercicios de sesión 1
        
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
        
        # Ejercicio 1: Escaneo corporal - debe mencionar parte del cuerpo
        if ejercicio_num == 1:
            ubicaciones = self.emotion_detector.detectar_ubicacion_corporal(mensaje)
            if ubicaciones:
                return True, None
            # 🔥 VOZ: Mensaje sin emoji
            return False, "¿En qué parte de tu cuerpo notaste tensión? Por ejemplo: cabeza, hombros, estómago."
        
        # Ejercicio 2: Respiración - debe indicar cómo se siente
        if ejercicio_num == 2:
            # 🔥 VOZ: Aceptar respuestas cortas como "bien", "mejor", "igual"
            respuestas_validas = ['bien', 'mejor', 'peor', 'igual', 'si', 'no', 'calma', 'tranquil']
            if any(palabra in mensaje_lower for palabra in respuestas_validas) or len(mensaje) > 5:
                return True, None
            return False, "¿Cómo te sientes después de respirar? Puedes decir: mejor, igual, más tranquilo."
        
        # Ejercicio 3: Nombrar emoción - debe mencionar una emoción
        if ejercicio_num == 3:
            emocion = self.emotion_detector.detectar_emocion(mensaje)
            if emocion[0]:
                return True, None
            return False, "Intenta identificar una emoción. Por ejemplo: tristeza, ansiedad, calma, alegría."
        
        # Ejercicio 4: Diario - debe tener "porque" o ser suficientemente descriptivo
        if ejercicio_num == 4:
            # 🔥 VOZ: Ser MUCHO más flexible
            tiene_porque = any(palabra in mensaje_lower for palabra in ['porque', 'por que', 'ya que', 'debido'])
            es_descriptivo = len(mensaje) > 15
            
            if tiene_porque or es_descriptivo:
                return True, None
            return False, "Intenta decir cómo te sientes y por qué. Por ejemplo: Me siento cansado porque trabajé mucho."
        
        # Por defecto, aceptar
        return True, None