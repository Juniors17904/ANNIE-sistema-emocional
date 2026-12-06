def obtener_ejercicios():
    """
    Sesión 1 - Atención Emocional
    4 ejercicios para identificar emociones
    """
    return [
        {
            "numero": 1,
            "nombre": "Escaneo corporal",
            "instrucciones": """Vamos a escanear tu cuerpo juntos para encontrar dónde vive tu emoción.

Instrucciones:

Primero, si puedes, cierra los ojos. Segundo, respira profundo tres veces, sin apuros. Tercero, recorre mentalmente tu cuerpo desde la cabeza hasta los pies.

Pregúntate: ¿Dónde siento tensión? ¿En mi pecho? ¿En mis hombros? ¿En mi estómago?

Tómate tu tiempo. No hay respuestas correctas o incorrectas.""",
            "pregunta_cierre": "¿En qué parte de tu cuerpo notaste más tensión o incomodidad?"
        },
        {
            "numero": 2,
            "nombre": "Respiración consciente",
            "instrucciones": """Perfecto. Ahora vamos a respirar juntos para calmar el cuerpo.

Vamos a hacer tres respiraciones profundas:

Ciclo uno: Inhala por la nariz contando hasta cuatro. Sostén contando hasta cuatro. Exhala por la boca contando hasta seis.

Ciclo dos: Inhala, sostén, exhala.

Ciclo tres: Inhala, sostén, exhala.

Hazlo ahora antes de responder. Enfócate solo en tu respiración.""",
            "pregunta_cierre": "Después de respirar, ¿cómo te sientes? ¿Notaste algún cambio?"
        },
        {
            "numero": 3,
            "nombre": "Nombrar tu emoción",
            "instrucciones": """Muy bien. Ya conectaste con tu cuerpo y respiraste.

Ahora es momento de ponerle nombre a lo que estás sintiendo.

¿Cuál de estas palabras describe mejor tu emoción ahora?

Tristeza: Me siento abatido, con ganas de llorar.
Ansiedad: Nerviosismo, inquietud, preocupación.
Frustración: Enojo, irritación, impotencia.
Calma: Tranquilidad, paz, relajación.
Confusión: No tengo claro qué siento.
Otra: Usa tu propia palabra.

Elige una emoción principal.""",
            "pregunta_cierre": "¿Qué emoción identificaste? Puedes usar una de la lista o tu propia palabra."
        },
        {
            "numero": 4,
            "nombre": "Registro emocional",
            "instrucciones": """Último ejercicio. Vamos a hacer un registro rápido.

Completa esta frase:

Hoy me siento algo, porque algo.

Ejemplo:
Hoy me siento cansado porque tuve mucho trabajo.
Hoy me siento ansioso porque tengo un examen mañana.

Escribe lo primero que venga a tu mente. No lo pienses demasiado.""",
            "pregunta_cierre": "Escribe tu frase: Hoy me siento algo, porque algo."
        }
    ]

def obtener_mensaje_inicial():
    """Mensaje de inicio de la sesión 1"""
    return """¡Hola! Me alegra que estés aquí.

Hoy empezamos tu primera sesión de Atención Emocional.

Nuestro objetivo es aprender a identificar qué sientes y dónde lo sientes en tu cuerpo.

Esto tiene una duración de 10 a 15 minutos.

Haremos 4 ejercicios cortos y prácticos. Vamos a tu ritmo, sin apuros.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Una petición antes de empezar:

Sé honesto. Completamente honesto.

No escribas lo que crees que "debería" sentir.
No escribas lo que suena "bien" o "correcto".

Escribe lo que realmente sientes. Aunque sea incómodo. Aunque sea confuso.

Este es un espacio seguro. Sin juicios.

Tu sinceridad no solo ayuda al estudio.
Te ayuda a ti. Es la única forma de que este proceso funcione.

Si no eres honesto conmigo, no puedo ayudarte de verdad.

¿Trato?"""