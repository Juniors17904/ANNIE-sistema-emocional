"""
Motor de Respuestas Empáticas
Genera respuestas adaptadas según la emoción detectada
OPTIMIZADO PARA VOZ - Sin emojis ni markdown
"""
import random
import re

RESPUESTAS_EMPATICAS = {
    'tristeza': [
        "Lamento que te sientas así. La tristeza es una emoción válida y está bien sentirla.",
        "Entiendo que estés pasando por un momento difícil. Gracias por compartir cómo te sientes.",
        "La tristeza puede ser abrumadora. Estoy aquí para acompañarte en este proceso."
    ],
    
    'ansiedad': [
        "Entiendo que te sientas ansioso. La ansiedad es muy común y podemos trabajar en ella.",
        "La ansiedad puede ser muy incómoda. Gracias por compartir lo que sientes.",
        "Reconozco que la ansiedad puede ser abrumadora. Vamos a trabajar juntos en esto."
    ],
    
    'enojo': [
        "Es válido sentir enojo. Esa emoción nos indica que algo nos importa.",
        "La frustración y el enojo son emociones legítimas. Gracias por compartirlo.",
        "Entiendo tu frustración. Vamos a trabajar en procesar esa emoción."
    ],
    
    'miedo': [
        "El miedo es una emoción protectora. Gracias por confiar en mí para compartirlo.",
        "Entiendo que sientas miedo. Es una emoción muy humana y válida.",
        "Reconozco tu valentía al compartir ese miedo. Vamos a trabajar en él."
    ],
    
    'estres': [
        "El estrés puede ser muy agotador. Gracias por compartir cómo te afecta.",
        "Entiendo que estés estresado. Es una respuesta normal a situaciones demandantes.",
        "El estrés es muy común. Vamos a trabajar en manejarlo juntos."
    ],
    
    'confusion': [
        "La confusión es incómoda, pero es el primer paso para la claridad.",
        "Entiendo que no tengas claro lo que sientes. Vamos a explorarlo juntos.",
        "Es válido sentirse confundido. Trabajaremos en identificar qué hay debajo."
    ],
    
    'positivo': [
        "Me alegra saber que te sientes bien. Eso es maravilloso.",
        "Qué bueno que estés en un buen momento. Aprovechemos esa energía positiva.",
        "Es excelente que te sientas así. Celebremos ese estado emocional."
    ],
    
    'neutro': [
        "Gracias por compartir cómo te sientes. La calma también es valiosa.",
        "Estar en un estado neutro está bien. No siempre tenemos que sentir emociones intensas.",
        "Entiendo. A veces simplemente estamos, y eso está bien."
    ]
}

def generar_respuesta_empatica(emocion, intensidad='media'):
    """
    Genera una respuesta empática según la emoción detectada
    
    Args:
        emocion: str - tristeza, ansiedad, enojo, miedo, estres, confusion, positivo, neutro
        intensidad: str - baja, media, alta (para futuro uso)
    
    Returns:
        str - Respuesta empática
    """
    # Si la emoción no está en el diccionario, usar neutro
    if emocion not in RESPUESTAS_EMPATICAS:
        emocion = 'neutro'
    
    # Seleccionar una respuesta aleatoria para variedad
    return random.choice(RESPUESTAS_EMPATICAS[emocion])


def generar_pregunta_profundizacion(emocion):
    """
    Genera pregunta para profundizar en la ubicación física de la emoción
    
    Returns:
        str - Pregunta sobre ubicación corporal
    """
    if emocion in ['tristeza', 'miedo']:
        return "¿Dónde sientes esa emoción en tu cuerpo? ¿En el pecho, la garganta, los ojos?"
    elif emocion in ['ansiedad', 'estres']:
        return "¿Dónde sientes esa emoción en tu cuerpo? ¿En el pecho, el estómago, los hombros, la cabeza?"
    elif emocion == 'enojo':
        return "¿Dónde sientes esa emoción en tu cuerpo? ¿En la mandíbula, los puños, el pecho, la cabeza?"
    elif emocion == 'positivo':
        return "¿Dónde sientes esa sensación positiva? ¿En el pecho, el estómago, todo el cuerpo?"
    else:
        return "¿Dónde notas esa emoción físicamente? ¿En alguna parte específica de tu cuerpo?"


def validar_ubicacion_corporal(respuesta_usuario):
    """
    Valida que el usuario haya identificado una ubicación corporal
    y genera una transición más empática y menos brusca
    
    Returns:
        str - Mensaje de validación con transición suave
    """
    # Detectar partes del cuerpo mencionadas
    partes_cuerpo = {
        'cabeza': ['cabeza', 'frente', 'sien'],
        'pecho': ['pecho', 'corazón', 'corazon'],
        'garganta': ['garganta', 'cuello'],
        'estómago': ['estómago', 'estomago', 'barriga', 'panza'],
        'hombros': ['hombros', 'hombro', 'espalda'],
        'brazos': ['brazos', 'manos'],
        'piernas': ['piernas', 'pies'],
        'ojos': ['ojos','ojo'],
        'todo': ['todo', 'todas partes', 'en todas partes']
    }
    
    respuesta_lower = respuesta_usuario.lower()
    ubicacion_encontrada = None

    # Buscar qué parte del cuerpo mencionó (con word boundaries para evitar matches parciales)
    for parte, variantes in partes_cuerpo.items():
        for variante in variantes:
            # Usar regex con word boundaries para evitar que "siento" detecte "sien"
            patron = r'\b' + re.escape(variante) + r'\b'
            if re.search(patron, respuesta_lower):
                ubicacion_encontrada = parte
                break
        if ubicacion_encontrada:
            break
    
    # RESPUESTA CON VALIDACIÓN Y TRANSICIÓN EMPÁTICA
    if ubicacion_encontrada:
        # Mensajes específicos por ubicación corporal
        mensajes_ubicacion = {
            'ojos': """Gracias por compartir eso conmigo. 

Sentir emociones en los ojos es muy común. A veces se manifiesta como lágrimas, presión o sensación de cansancio.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes.""",
            
            
            'cabeza': """Gracias por compartir eso conmigo. 

Sentir emociones en la cabeza es muy común. A veces se manifiesta como presión, pesadez, confusión mental o incluso dolor.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes.""",
            
            'pecho': """Gracias por compartir eso conmigo. 

El pecho es donde muchas personas sienten sus emociones más intensas. Es como si el corazón cargara con el peso de lo que sentimos.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes.""",
            
            'garganta': """Gracias por compartir eso conmigo. 

La garganta es un lugar muy común para sentir emociones. A veces se siente como un nudo, como si no pudiéramos tragar o hablar.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes.""",
            
            'estómago': """Gracias por compartir eso conmigo. 

El estómago es conocido como nuestro segundo cerebro. Muchas emociones se sienten ahí, desde mariposas hasta nudos.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes.""",
            
            'hombros': """Gracias por compartir eso conmigo. 

Los hombros y la espalda suelen cargar con la tensión emocional. Es como si literalmente lleváramos un peso sobre ellos.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes.""",
            
            'todo': """Gracias por compartir eso conmigo. 

Cuando una emoción se siente en todo el cuerpo, nos está diciendo que es muy intensa. Es completamente válido.

Lo importante es que ya diste el primer paso: reconocer qué sientes.""",
            
            'default': """Gracias por compartir eso conmigo. 

Esa consciencia de dónde sientes tus emociones es muy valiosa. Muchas personas nunca se detienen a notar esto.

Lo importante es que ya diste el primer paso: reconocer qué sientes y dónde lo sientes."""
        }
        
        # Seleccionar mensaje según ubicación
        mensaje_validacion = mensajes_ubicacion.get(ubicacion_encontrada, mensajes_ubicacion['default'])
        
        # TRANSICIÓN EMPÁTICA (menos brusca, sin markdown) - Pregunta por intensidad
        transicion = """

Ahora, para entender mejor lo que estás sintiendo:

Del uno al diez, ¿qué tan fuerte es lo que sientes ahora?

Donde uno es muy leve y diez es muy intenso."""

        return mensaje_validacion + transicion
    
    else:
        # Si no identificó una ubicación específica
        return """Gracias por compartir.

No hay problema si no ubicas exactamente dónde lo sientes. Muchas personas necesitan práctica para desarrollar esa consciencia corporal.

Precisamente, eso es lo que trabajaremos hoy.

Pero primero, para entender mejor lo que estás sintiendo:

Del uno al diez, ¿qué tan fuerte es lo que sientes ahora?

Donde uno es muy leve y diez es muy intenso."""