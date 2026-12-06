# ANNIE — Sistema web de análisis emocional y predicción de riesgo

Proyecto de tesis de Ingeniería de Sistemas (Universidad César Vallejo, 2025) de **Juniors Murrugarra**.

ANNIE acompaña a los usuarios con un programa de sesiones conversacionales de 4 semanas sobre inteligencia emocional (atención, claridad y reparación emocional, test TMMS-24). Analiza el sentimiento de lo que escribe cada usuario y, con Machine Learning, estima su nivel de riesgo de crisis emocional para alertar a un administrador.

## Qué hace
- **Test TMMS-24** para medir atención, claridad y reparación emocional.
- **Programa de 8 sesiones** guiadas, con validación de respuestas por sesión.
- **Análisis de sentimiento** de los mensajes con un modelo **SVM**.
- **Predicción de riesgo** con **Random Forest** a partir del TMMS-24 y la evolución del sentimiento.
- **Panel de administración** para monitorear usuarios en riesgo y su evolución.

## Tecnologías
Python · Flask · SQLAlchemy · PostgreSQL · scikit-learn (Random Forest, SVM) · HTML, CSS y JavaScript

## Estructura
| Carpeta | Contenido |
|---|---|
| `routes/` | API REST: autenticación, test TMMS, sesiones y administración |
| `services/` | Motor de conversación, detector de emociones, predictor de riesgo y validadores |
| `models/` y `ml_models/` | Modelos SVM y Random Forest entrenados |
| `exercises/` | Ejercicios de las 8 sesiones |
| `frontend/` | Pantallas de usuario y panel de administración |
| `database/` | Modelos de datos y conexión |

## Cómo ejecutarlo
```bash
pip install -r requirements.txt
cp .env.example .env   # completar DATABASE_URL, SECRET_KEY, ADMIN_EMAIL y ADMIN_PASSWORD
python app.py
```

## Nota
Esta es la versión pública del código. Los datos de los participantes de la investigación y los documentos de la tesis no se incluyen, para proteger su privacidad.
