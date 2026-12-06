"""
Sistema de Detección de Emociones
Detecta emociones, ubicaciones corporales y sensaciones con sinónimos robustos
"""
import re

class EmotionDetector:
    def __init__(self):
        # Diccionario de emociones negativas
        self.EMOCIONES_NEGATIVAS = {
            'tristeza': [
                'triste', 'tristeza', 'deprimido', 'deprimida', 'depre',
                'devastado', 'devastada', 'destrozado', 'destrozada',
                'melancólico', 'melancólica', 'nostálgico', 'nostálgica',
                'desanimado', 'desanimada', 'desmotivado', 'desmotivada',
                'solo', 'sola', 'aislado', 'aislada', 'abandonado', 'abandonada',
                'sin esperanza', 'desesperanzado', 'perdido', 'perdida',
                'bajón', 'decaído', 'decaída', 'pa la caca', 'pal piso',
                'choteado', 'choteada'
            ],

            'estres': [
                'estresado', 'estresada', 'estrés', 'estres', 'agobiado', 'agobiada',
                'presionado', 'presionada', 'abrumado', 'abrumada', 'sobrecargado', 'sobrecargada',
                'full estresado', 'al tope', 'colapsado', 'colapsada', 'al límite',
                'saturado', 'saturada', 'desbordado', 'desbordada', 'no doy más',
                'cansado', 'cansada', 'agotado', 'agotada', 'exhausto', 'exhausta'
            ],

            'ansiedad': [
                'ansioso', 'ansiosa', 'ansiedad', 'nervioso', 'nerviosa', 'nervios',
                'preocupado', 'preocupada', 'inquieto', 'inquieta', 'intranquilo',
                'tenso', 'tensa', 'tension', 'tensión',
                'agitado', 'agitada', 'alterado', 'alterada',
                'pánico', 'panico', 'desesperado', 'desesperada',
                'con los nervios de punta', 'estallando',
                'incómodo', 'incómoda', 'incomodo', 'incomoda', 'incomodidad', 'malestar'
            ],
            
            'miedo': [
                'miedo', 'asustado', 'asustada', 'aterrado', 'aterrada',
                'terror', 'pánico', 'panico', 'pavor',
                'inseguro', 'insegura', 'temeroso', 'temerosa',
                'vulnerable', 'indefenso', 'indefensa', 'expuesto', 'expuesta',
                'cagado de miedo', 'muerto de miedo', 'con miedo', 'asustón'
            ],
            
            'enojo': [
                'enojado', 'enojada', 'molesto', 'molesta', 'enojo',
                'furioso', 'furiosa', 'ira', 'rabia', 'rabioso', 'rabiosa',
                'irritado', 'irritada', 'fastidiado', 'fastidiada',
                'frustrado', 'frustrada', 'frustración', 'frustracion', 'harto', 'harta',
                'resentido', 'resentida', 'amargado', 'amargada',
                'indignado', 'indignada', 'ofendido', 'ofendida',
                'arrecho', 'arrecha', 'cólerico', 'colérica', 'emperrado',
                'cabreado', 'cabreada', 'encabronado', 'encabronada',
                'full molesto', 'que arrecho', 'que rabia', 'que cólera'
            ],
            
            'confusion': [
                'confundido', 'confundida', 'confusión', 'confusion', 'perdido', 'perdida',
                'no sé', 'no se', 'nose', 'nse', 'desorientado', 'desorientada',
                'raro', 'rara', 'extraño', 'extraña', 'weird', 'confuso', 'confusa'
            ]
        }
        
        # Diccionario de emociones positivas
        self.EMOCIONES_POSITIVAS = {
            'alegria': [
                'feliz', 'alegre', 'contento', 'contenta', 'bien', 'happy',
                'muy bien', 'excelente', 'genial', 'increíble', 'maravilloso',
                'emocionado', 'emocionada', 'entusiasmado', 'entusiasmada',
                'eufórico', 'eufórica', 'radiante',
                'de pelos', 'bacán', 'bacan', 'chévere', 'chevere', 'full bien', 
                'la rompo', 'arriba', 'motivado', 'motivada'
            ],
            
            'calma': [
                'tranquilo', 'tranquila', 'calmado', 'calmada', 'calma',
                'en paz', 'sereno', 'serena', 'pacífico', 'pacífica',
                'relajado', 'relajada', 'zen', 'equilibrado', 'equilibrada',
                'fresh', 'relax', 'chilling', 'todo bien', 'chill'
            ]
        }
        
        # Respuestas vagas
        self.RESPUESTAS_VAGAS = {
            'negativas': [
                'mal', 'no muy bien', 'regular', 'feo', 'horrible', 
                'terrible', 'pésimo', 'pesimo', 'fatal',
                'de la patada', 'como el asco', 'como la mierda'
            ],
            'neutrales': [
                'más o menos', 'masomenos', 'maso', 'así así', 'asi asi',
                'ahí nomás', 'ahi nomas', 'x', 'medio mal',
                'normal', 'nada especial', 'igual', 'lo mismo', 'meh'
            ],
            'positivas': [
                'bien', 'todo bien', 'okay', 'ok', 'tranqui'
            ],
            'evasivas': [
                'no sé', 'no se', 'nose', 'nse', 'ni idea', 'no lo sé', 'no lo se',
                'no sabría decir', 'no estoy seguro', 'no estoy segura',
                'nada', 'nada en particular', 'normal nomás', 'normal nomas',
                'igual que siempre'
            ]
        }
        
        # Ubicaciones corporales
        self.UBICACIONES_CORPORALES = {
            'cabeza': [
                'cabeza', 'frente', 'sien', 'sienes', 'cráneo', 'craneo',
                'en la cabeza', 'me duele la cabeza', 'dolor de cabeza'
            ],
            'cara': [
                'cara', 'rostro', 'ojos', 'mandíbula', 'mandibula',
                'dientes', 'muelas', 'quijada', 'mejillas'
            ],
            'garganta': [
                'garganta', 'cuello', 'nudo en la garganta', 'tragando',
                'como si no pudiera respirar', 'ahogado', 'ahogada'
            ],
            'hombros': [
                'hombros', 'hombro', 'espalda alta', 'parte alta de la espalda',
                'omóplatos', 'omoplatos', 'trapecio'
            ],
            'pecho': [
                'pecho', 'corazón', 'corazon', 'torax', 'tórax',
                'en el centro', 'presión en el pecho', 'presion en el pecho',
                'opresión', 'opresion', 'como un peso', 'me cuesta respirar',
                'no puedo respirar bien', 'como si algo me apretara',
                'latidos', 'palpitaciones'
            ],
            'estomago': [
                'estómago', 'estomago', 'barriga', 'panza', 'abdomen',
                'vientre', 'tripa', 'guata',
                'nudo en el estómago', 'nudo en el estomago',
                'mariposas', 'revuelto', 'como si tuviera algo',
                'vacío en el estómago', 'vacio en el estomago'
            ],
            'espalda': [
                'espalda', 'columna', 'lumbares', 'zona lumbar',
                'espalda baja', 'riñones', 'rinones'
            ],
            'brazos': [
                'brazos', 'manos', 'dedos', 'muñecas', 'munecas',
                'antebrazos', 'codos'
            ],
            'piernas': [
                'piernas', 'muslos', 'rodillas', 'pantorrillas',
                'pies', 'tobillos', 'dedos de los pies'
            ],
            'todo_cuerpo': [
                'todo el cuerpo', 'en todas partes', 'por todos lados',
                'cuerpo completo', 'enterito', 'todo', 'en general',
                'no sé dónde', 'no se donde', 'en varios lados'
            ],
            'ningun_lugar': [
                'en ningún lado', 'en ningun lado', 'en ninguna parte',
                'no lo siento físicamente', 'no lo siento fisicamente',
                'no siento nada', 'solo mental', 'solo en mi mente',
                'no físicamente', 'no fisicamente', 'no en mi cuerpo'
            ]
        }
        
        # Sensaciones físicas
        self.SENSACIONES_FISICAS = {
            'tension': [
                'tensión', 'tension', 'tenso', 'tensa', 'rígido', 'rigido',
                'duro', 'dura', 'apretado', 'apretada', 'contraído', 'contraido',
                'tirante', 'cargado', 'cargada'
            ],
            'presion': [
                'presión', 'presion', 'peso', 'como si algo me aplastara',
                'opresión', 'opresion', 'como una roca', 'pesadez',
                'como un elefante encima'
            ],
            'dolor': [
                'dolor', 'duele', 'me duele', 'punzada', 'punzadas',
                'pinchazo', 'pinchazos', 'adolorido', 'adolorida'
            ],
            'nudo': [
                'nudo', 'atascado', 'atascada', 'bloqueado', 'bloqueada',
                'apretado', 'como si estuviera cerrado'
            ],
            'vacio': [
                'vacío', 'vacio', 'hueco', 'como si faltara algo',
                'nada', 'ausencia'
            ],
            'calor': [
                'calor', 'caliente', 'ardor', 'ardiendo', 'quemando',
                'fogaje', 'bochorno'
            ],
            'frio': [
                'frío', 'frio', 'helado', 'helada', 'congelado', 'congelada',
                'escalofríos', 'escalofrios'
            ],
            'palpitaciones': [
                'palpitaciones', 'latidos', 'corazón acelerado', 'corazon acelerado',
                'late rápido', 'late rapido', 'taquicardia', 'bombea fuerte'
            ],
            'temblor': [
                'temblor', 'temblando', 'tiemblo', 'sacudiéndome', 'sacudiendome',
                'me tiembla', 'agitado'
            ],
            'revuelto': [
                'revuelto', 'revolución', 'revolucion', 'mariposas',
                'removido', 'inquieto por dentro', 'como si se moviera'
            ]
        }
        
        # Respuestas afirmativas
        self.RESPUESTAS_AFIRMATIVAS = [
            'sí', 'si', 'yes', 'yep', 'yeah', 'ok', 'okay', 'okey',
            'vale', 'dale', 'va', 'sep', 'see', 'sis',
            'claro', 'por supuesto', 'obvio', 'obviamente', 'seguro',
            'de una', 'ya', 'yapo', 'ok entonces', 'bueno',
            'claro que sí', 'claro que si', 'por supuesto que sí', 
            'por supuesto que si', 'vamos', 'hagámoslo', 'hagamoslo',
            'supongo', 'creo que sí', 'creo que si', 'puede ser', 'tal vez',
            'lo intentaré', 'lo intentare', 'puedo intentar', 'listo', 'lista',
            'estoy listo', 'estoy lista'
        ]
        
        # Respuestas negativas
        self.RESPUESTAS_NEGATIVAS = [
            'no', 'nope', 'nop', 'nel', 'no puedo', 'no quiero',
            'todavía no', 'aun no', 'aún no', 'no estoy listo',
            'no estoy lista', 'no ahora', 'después', 'luego',
            'espera', 'dame un momento', 'no gracias', 'prefiero no',
            'no por ahora', 'mejor no', 'creo que no', 'mejor después',
            'no todavía', 'en un rato', 'más tarde', 'todavia' ,'todavia no'
        ]
    
    def detectar_emocion(self, texto):
        """
        Detecta emoción específica en el texto
        Retorna: (emocion, categoria) o (None, None)
        """
        texto_lower = texto.lower().strip()
        
        # Buscar emociones negativas
        for emocion, palabras in self.EMOCIONES_NEGATIVAS.items():
            for palabra in palabras:
                patron = r'\b' + re.escape(palabra) + r'\b'
                if re.search(patron, texto_lower):
                    return (emocion, 'negativa')
        
        # Buscar emociones positivas
        for emocion, palabras in self.EMOCIONES_POSITIVAS.items():
            for palabra in palabras:
                patron = r'\b' + re.escape(palabra) + r'\b'
                if re.search(patron, texto_lower):
                    return (emocion, 'positiva')
        
        return (None, None)
    
    def detectar_respuesta_vaga(self, texto):
        """
        Detecta si es una respuesta vaga y de qué tipo
        Retorna: 'negativa_vaga', 'positiva_vaga', 'neutral_vaga', 'evasiva' o None
        """
        texto_lower = texto.lower().strip()
        
        for palabra in self.RESPUESTAS_VAGAS['negativas']:
            if palabra in texto_lower:
                return 'negativa_vaga'
        
        for palabra in self.RESPUESTAS_VAGAS['positivas']:
            if palabra in texto_lower:
                return 'positiva_vaga'
        
        for palabra in self.RESPUESTAS_VAGAS['evasivas']:
            if palabra in texto_lower:
                return 'evasiva'
        
        for palabra in self.RESPUESTAS_VAGAS['neutrales']:
            if palabra in texto_lower:
                return 'neutral_vaga'
        
        return None
    
    def detectar_ubicacion_corporal(self, texto):
        """
        Detecta ubicaciones corporales mencionadas
        Retorna: lista de ubicaciones encontradas
        """
        texto_lower = texto.lower().strip()
        ubicaciones_encontradas = []
        
        for ubicacion, palabras in self.UBICACIONES_CORPORALES.items():
            for palabra in palabras:
                if palabra in texto_lower:
                    if ubicacion not in ubicaciones_encontradas:
                        ubicaciones_encontradas.append(ubicacion)
                    break
        
        return ubicaciones_encontradas
    
    def detectar_sensacion(self, texto):
        """
        Detecta tipo de sensación física descrita
        Retorna: sensacion o None
        """
        texto_lower = texto.lower().strip()
        
        for sensacion, palabras in self.SENSACIONES_FISICAS.items():
            for palabra in palabras:
                if palabra in texto_lower:
                    return sensacion
        
        return None
    
    def es_respuesta_afirmativa(self, texto):
        """
        Detecta si el usuario dijo que sí
        Retorna: True o False
        """
        texto_lower = texto.lower().strip()
        return any(afirm in texto_lower for afirm in self.RESPUESTAS_AFIRMATIVAS)
    
    def es_respuesta_negativa(self, texto):
        """
        Detecta si el usuario dijo que no
        Retorna: True o False
        """
        texto_lower = texto.lower().strip()
        return any(neg in texto_lower for neg in self.RESPUESTAS_NEGATIVAS)