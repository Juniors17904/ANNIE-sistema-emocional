"""
Gestor de Ejercicios Terapéuticos
Administra y entrega ejercicios según la semana y contexto
"""

class ExerciseManager:
    def __init__(self):
        self.ejercicios = {
            # ===== SEMANA 1: ATENCIÓN EMOCIONAL =====
            'semana1': {
                'escaneo_corporal': {
                    'nombre': 'Escaneo Corporal',
                    'duracion': '2-3 minutos',
                    'objetivo': 'Conectar emociones con sensaciones físicas',
                    'instrucciones': """📝 EJERCICIO: Escaneo Corporal (2-3 minutos)

Pasos:
1️⃣ Si puedes, cierra los ojos (o baja la mirada)
2️⃣ Respira profundo 3 veces: Inhala... Exhala...
3️⃣ Ahora vamos a escanear tu cuerpo de la cabeza a los pies
4️⃣ Presta atención a cada zona y pregúntate:
   • ¿Hay tensión aquí?
   • ¿Se siente pesado o ligero?
   • ¿Hay calor, frío, presión?
   • Solo OBSERVA, sin juzgar

Zonas a escanear:
🧠 Cabeza y frente
👁️ Ojos y mandíbula  
🫁 Cuello y hombros
💓 Pecho y corazón
🫃 Estómago y abdomen
🦵 Piernas y pies

Tómate 2 minutos para hacerlo AHORA. Cuando termines, regresa y cuéntame:

¿Qué encontraste? ¿En qué zonas sentiste más tensión o malestar?"""
                },
                'rueda_emociones': {
                    'nombre': 'Rueda de Emociones',
                    'duracion': '2 minutos',
                    'objetivo': 'Identificar emociones específicas',
                    'instrucciones': """📝 EJERCICIO: Rueda de Emociones

A veces decimos "estoy mal" pero eso es muy general. Vamos a ser más específicos.

Identifica tu emoción:

TRISTEZA:
- Melancólico, desesperanzado, solo, decepcionado

ANSIEDAD:
- Nervioso, preocupado, inquieto, estresado, tenso

IRA:
- Frustrado, irritado, molesto, resentido, furioso

MIEDO:
- Asustado, vulnerable, inseguro, aterrado

ALEGRÍA:
- Feliz, entusiasmado, esperanzado, agradecido

CALMA:
- Tranquilo, sereno, relajado, en paz

¿Cuál palabra describe MEJOR lo que sientes ahora?"""
                },
                'intensidad_emocional': {
                    'nombre': 'Escala de Intensidad',
                    'duracion': '1 minuto',
                    'objetivo': 'Medir la fuerza de las emociones',
                    'instrucciones': """📝 EJERCICIO: Escala de Intensidad

Las emociones no son solo "sí/no", tienen intensidad.

En una escala del 1 al 10:
- 1-3: Leve (apenas lo notas)
- 4-6: Moderado (presente pero manejable)
- 7-9: Fuerte (difícil de ignorar)
- 10: Abrumador (no puedes pensar en otra cosa)

Pregúntate ahora:
¿Qué tan intensa es la emoción que sientes? Del 1 al 10.

Dime tu número."""
                },
                'diario_emocional': {
                    'nombre': 'Diario Emocional',
                    'duracion': '5 minutos',
                    'objetivo': 'Crear conciencia de patrones',
                    'instrucciones': """📝 EJERCICIO: Diario Emocional

Antes de dormir HOY, anota en tu celular o cuaderno:

Formato:
- Emoción 1: [nombre] - [hora] - Intensidad [1-10]
- Emoción 2: [nombre] - [hora] - Intensidad [1-10]
- Emoción 3: [nombre] - [hora] - Intensidad [1-10]

Ejemplo:
- Ansiedad - 9:00 AM - 7/10
- Calma - 2:00 PM - 5/10
- Frustración - 6:00 PM - 8/10

Hazlo durante toda esta semana.

¿Puedes comprometerte a intentarlo hoy?"""
                }
            },
            
            # ===== SEMANA 2: CLARIDAD EMOCIONAL =====
            'semana2': {
                'cinco_porques': {
                    'nombre': 'Los 5 Por Qués',
                    'duracion': '3-5 minutos',
                    'objetivo': 'Encontrar la raíz de las emociones',
                    'instrucciones': """📝 EJERCICIO: Los 5 Por Qués

Vamos a descubrir QUÉ está causando realmente tu emoción.

Método:
Pregúntate "¿Por qué?" 5 veces seguidas.

Ejemplo:
1. ¿Por qué estoy triste? → Porque discutí con mi amigo
2. ¿Por qué me afecta tanto? → Porque valoro su opinión
3. ¿Por qué valoro su opinión? → Porque temo perder su amistad
4. ¿Por qué temo perderla? → Porque me hace sentir aceptado
5. ¿Por qué necesito esa aceptación? → Porque no confío en mí mismo

Ahora tú:
Piensa en una emoción que sientes y pregúntate:
1. ¿Por qué la siento?"""
                },
                'registro_pensamiento': {
                    'nombre': 'Registro Pensamiento-Emoción',
                    'duracion': '3 minutos',
                    'objetivo': 'Conectar pensamientos con emociones',
                    'instrucciones': """📝 EJERCICIO: Pensamiento → Emoción

Tus PENSAMIENTOS crean tus EMOCIONES.

Formato:
📌 Situación: [¿Qué pasó?]
💭 Pensamiento: [¿Qué pensaste?]
😔 Emoción: [¿Qué sentiste?] - Intensidad [1-10]

Ejemplo:
📌 Situación: Mi jefe no respondió mi email
💭 Pensamiento: "Está enojado conmigo"
😔 Emoción: Ansiedad - 8/10

Ahora tú:
Cuéntame una situación reciente y completemos el registro juntos."""
                },
                'evidencias': {
                    'nombre': 'Detective Emocional',
                    'duracion': '5 minutos',
                    'objetivo': 'Cuestionar pensamientos negativos',
                    'instrucciones': """📝 EJERCICIO: Detective Emocional

Tus pensamientos NO siempre son hechos. Investiguemos.

Pensamiento negativo: [El que tienes]

EVIDENCIAS A FAVOR (hechos reales):
- ¿Qué pasó EXACTAMENTE?
- ¿Hay pruebas concretas?

EVIDENCIAS EN CONTRA:
- ¿Hay momentos donde pasó lo contrario?
- ¿Qué diría un amigo objetivo?

INTERPRETACIÓN ALTERNATIVA:
- ¿Hay otra forma de ver esto?
- ¿Qué más podría significar?

Practiquemos con un pensamiento negativo tuyo.
¿Cuál es?"""
                },
                'diario_causas': {
                    'nombre': 'Diario de Causas',
                    'duracion': '5 minutos al día',
                    'objetivo': 'Identificar patrones',
                    'instrucciones': """📝 EJERCICIO: Diario de Causas

Esta semana, cuando sientas algo fuerte, anota:

Formato:
- Emoción: [nombre] - [intensidad 1-10]
- ¿Qué pasó JUSTO antes?
- ¿Qué pensé en ese momento?
- ¿Es la primera vez o es recurrente?

Ejemplo:
- Emoción: Frustración - 7/10
- Pasó: Mi hermano no me escuchó
- Pensé: "Nunca me toma en serio"
- Recurrente: Sí, pasa seguido

Hazlo al menos 3 veces esta semana.
¿Puedes comprometerte?"""
                }
            },
            
            # ===== SEMANA 3: REPARACIÓN EMOCIONAL =====
            'semana3': {
                'respiracion_478': {
                    'nombre': 'Respiración 4-7-8',
                    'duracion': '2 minutos',
                    'objetivo': 'Calmar el sistema nervioso',
                    'instrucciones': """📝 EJERCICIO: Respiración 4-7-8

Esta técnica activa tu sistema de relajación.

Pasos:
1. Inhala por la nariz contando hasta 4
2. Aguanta la respiración contando hasta 7
3. Exhala por la boca contando hasta 8
4. Repite 4 veces

Hagámoslo AHORA juntos:

Ciclo 1... Inhala (1, 2, 3, 4) → Aguanta (1...7) → Exhala (1...8)
Ciclo 2... Inhala (1, 2, 3, 4) → Aguanta (1...7) → Exhala (1...8)
Ciclo 3... Inhala (1, 2, 3, 4) → Aguanta (1...7) → Exhala (1...8)
Ciclo 4... Inhala (1, 2, 3, 4) → Aguanta (1...7) → Exhala (1...8)

¿Cómo te sientes ahora? ¿Notaste algún cambio?"""
                },
                'tecnica_stop': {
                    'nombre': 'Técnica STOP',
                    'duracion': '1 minuto',
                    'objetivo': 'Pausar reacciones impulsivas',
                    'instrucciones': """📝 EJERCICIO: Técnica STOP

Cuando te sientas abrumado, usa esto:

S - STOP (Detente, pausa física)
T - TOMA un respiro profundo
O - OBSERVA qué sientes sin juzgar
P - PROCEDE con calma

Ejemplo:
Estás en una discusión acalorada:
- S: Levanta la mano y di "dame un momento"
- T: Respira profundo 3 veces
- O: "Estoy muy enojado, mi corazón late rápido"
- P: "Vamos a hablar cuando esté más calmado"

¿En qué situación podrías usar STOP esta semana?"""
                },
                'reestructuracion': {
                    'nombre': 'Reestructuración Cognitiva',
                    'duracion': '5 minutos',
                    'objetivo': 'Cambiar pensamientos negativos',
                    'instrucciones': """📝 EJERCICIO: Cambio de Narrativa

Tus pensamientos crean tus emociones. Cambiemos la historia.

Pensamiento negativo: [El tuyo]

Preguntas para reestructurar:
1. ¿Es esto 100% cierto SIEMPRE?
2. ¿Qué le dirías a un amigo que piensa eso?
3. ¿Hay evidencia de lo contrario?
4. ¿Estoy exagerando o generalizando?

Nueva versión balanceada:
En lugar de: "Soy un fracaso"
Intenta: "Cometí un error, pero puedo aprender de esto"

Ahora tú:
Dame un pensamiento negativo que tengas y lo reestructuramos juntos."""
                },
                'activacion_conductual': {
                    'nombre': 'Acción Anti-Tristeza',
                    'duracion': '10-15 minutos',
                    'objetivo': 'Cambiar emoción con acción',
                    'instrucciones': """📝 EJERCICIO: Activación Conductual

Cuando estés triste/ansioso, NO te quedes inmóvil. ACTÚA.

Elige UNA acción para HOY:

☀️ Sal al sol 10 minutos
🚶 Camina 15 minutos
📞 Llama a alguien querido
🎵 Escucha música que te guste
💪 Haz ejercicio 5 minutos
📝 Escribe 3 cosas por las que estás agradecido
🎨 Haz algo creativo (dibuja, cocina)

No pienses, solo elige UNA y hazla en las próximas 2 horas.

¿Cuál eliges?"""
                }
            },
            
            # ===== SEMANA 4: INTEGRACIÓN =====
            'semana4': {
                'protocolo_completo': {
                    'nombre': 'Protocolo Completo (3 Pasos)',
                    'duracion': '5-10 minutos',
                    'objetivo': 'Aplicar las 3 habilidades juntas',
                    'instrucciones': """📝 EJERCICIO: Protocolo Completo

Cuando sientas una emoción fuerte, sigue estos 3 pasos:

1️⃣ IDENTIFICAR (Atención)
- ¿Qué emoción es? (nombre específico)
- ¿Dónde la siento en mi cuerpo?
- ¿Qué tan intensa es? (1-10)

2️⃣ CLARIFICAR (Claridad)
- ¿Por qué la siento?
- ¿Qué pensamiento la causó?
- ¿Es este pensamiento realista?

3️⃣ REGULAR (Reparación)
- ¿Qué técnica puedo usar? (respiración, STOP, reestructurar)
- ¿Qué acción me ayudaría? (caminar, llamar a alguien)

Practiquemos con algo que te pasó HOY.
Cuéntame una situación emocional reciente."""
                },
                'reflexion_final': {
                    'nombre': 'Reflexión del Proceso',
                    'duracion': '10 minutos',
                    'objetivo': 'Consolidar aprendizajes',
                    'instrucciones': """📝 EJERCICIO: Reflexión Final

Has completado casi todas las sesiones. Reflexionemos.

Preguntas:

1. ¿Qué aprendiste sobre TI mismo en estas semanas?

2. ¿Cuál habilidad te costó más? (Identificar, Clarificar o Regular)

3. ¿Cuál ejercicio te ayudó MÁS?

4. ¿Qué situación manejaste MEJOR gracias a ANNIE?

5. ¿Qué seguirás practicando después de terminar?

Tómate tu tiempo para responder.
Tus respuestas me ayudarán a entender tu progreso."""
                }
            }
        }
    
    def obtener_ejercicio(self, semana, tipo_ejercicio):
        """Obtiene un ejercicio específico"""
        semana_key = f'semana{semana}'
        if semana_key in self.ejercicios and tipo_ejercicio in self.ejercicios[semana_key]:
            return self.ejercicios[semana_key][tipo_ejercicio]
        return None
    
    def obtener_ejercicios_semana(self, semana):
        """Obtiene todos los ejercicios de una semana"""
        semana_key = f'semana{semana}'
        if semana_key in self.ejercicios:
            return self.ejercicios[semana_key]
        return {}
    
    def sugerir_ejercicio_por_sesion(self, semana, numero_mensaje_en_sesion):
        """
        Sugiere ejercicio según la semana y momento de la sesión
        MODIFICADO: Ahora espera más mensajes antes de ofrecer ejercicio
        """
        # Mapeo de qué ejercicio usar según el momento
        # CAMBIO CRÍTICO: Ejercicios se ofrecen después de más conversación
        mapeo = {
            1: {  # Semana 1
                7: 'escaneo_corporal',  # Mensaje 7 (antes era 2)
            },
            2: {  # Semana 2
                7: 'cinco_porques',
            },
            3: {  # Semana 3
                7: 'respiracion_478',
            },
            4: {  # Semana 4
                7: 'protocolo_completo',
            }
        }
        
        ejercicios_semana = self.obtener_ejercicios_semana(semana)
        
        if not ejercicios_semana:
            return None
        
        if semana in mapeo and numero_mensaje_en_sesion in mapeo[semana]:
            ejercicio_key = mapeo[semana][numero_mensaje_en_sesion]
            return ejercicios_semana.get(ejercicio_key)
        
        return None