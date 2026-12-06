"""
Sesión 2 - Atención Emocional: Intensidad y Regulación
Ejercicios 5-8: Identificar emociones y medir su intensidad
"""

def obtener_ejercicios():
    """
    Sesión 2 - Atención Emocional
    4 ejercicios para identificar y medir emociones
    """
    return [
        {
            "numero": 1,
            "nombre": "Identificar emoción actual",
            "instrucciones": """Ahora vamos a identificar qué estás sintiendo en este momento.

Tómate un momento para conectar contigo mismo.

Pregúntate: ¿Qué estoy sintiendo AHORA mismo? No lo que sentí ayer o hace una hora. Ahora.

Puede ser una emoción como:
- Calma
- Ansiedad
- Tristeza
- Alegría
- Frustración
- Cansancio
- Confusión

O puedes usar tus propias palabras.""",
            "pregunta_cierre": "¿Qué emoción estás sintiendo en este momento?"
        },
        {
            "numero": 2,
            "nombre": "Escala de intensidad",
            "instrucciones": """Muy bien. Ahora vamos a medir qué tan intensa es esa emoción.

Piensa en una escala del uno al diez:

Uno significa: Apenas la siento, es muy suave.
Cinco significa: La siento de forma moderada.
Diez significa: Es muy intensa, casi abrumadora.

No hay respuestas correctas o incorrectas. Solo tu experiencia.""",
            "pregunta_cierre": "Del uno al diez, ¿qué tan intensa es tu emoción ahora?"
        },
        {
            "numero": 3,
            "nombre": "Respiración cuadrada",
            "instrucciones": """Perfecto. Ahora vamos a usar la respiración cuadrada para regular esa emoción.

La respiración cuadrada tiene cuatro pasos iguales:

Paso uno: Inhala por la nariz contando hasta cuatro.
Paso dos: Sostén el aire contando hasta cuatro.
Paso tres: Exhala por la boca contando hasta cuatro.
Paso cuatro: Espera sin aire contando hasta cuatro.

Vamos a hacer tres ciclos completos.

Hazlo ahora antes de continuar. Enfócate en contar y en tu respiración.""",
            "pregunta_cierre": "Después de respirar, ¿cómo te sientes? ¿Cambió algo?"
        },
        {
            "numero": 4,
            "nombre": "Registro emocional completo",
            "instrucciones": """Último ejercicio. Vamos a hacer un registro completo.

Completa esta frase con tu emoción, intensidad, y qué la provocó:

Hoy me siento [emoción] con intensidad [número del uno al diez] porque [razón].

Ejemplo:
Hoy me siento ansioso con intensidad siete porque tengo una presentación mañana.

Hoy me siento calmado con intensidad tres porque hice ejercicio.

Escribe lo primero que venga a tu mente.""",
            "pregunta_cierre": "Escribe tu registro: Hoy me siento [emoción] con intensidad [número] porque [razón]."
        }
    ]

def obtener_mensaje_inicial():
    """Mensaje de inicio de la sesión 2"""
    return """¡Hola de nuevo! Me alegra verte.

Hoy es tu segunda sesión de Atención Emocional.

En la sesión anterior aprendiste a identificar dónde sientes tus emociones en el cuerpo.

Hoy vamos a profundizar: aprenderás a medir qué tan intensas son tus emociones y cómo regularlas.

Esto tiene una duración de diez a quince minutos.

Haremos cuatro ejercicios prácticos. Vamos a tu ritmo, sin presión."""