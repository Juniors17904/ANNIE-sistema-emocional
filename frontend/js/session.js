// ============================================
// SESSION.JS - ANNIE
// Lógica JavaScript para la página de encuentros
// ============================================

// ========================================
// VERIFICAR SI USUARIO YA COMPLETÓ TODO
// ========================================
window.addEventListener('DOMContentLoaded', function() {
    const userId = localStorage.getItem('user_id');

    if (!userId) {
        window.location.href = '/login.html';
        return;
    }

    // Verificar si el usuario completó el programa
    fetch(`/api/tmms/progreso/${userId}`)
        .then(response => response.json())
        .then(data => {
            // Si completó las 8 sesiones Y el test final, redirigir a página de completado
            if (data.sesiones_completadas >= 8 && data.test_final_completado) {
                console.log('[PROGRAMA COMPLETADO] Redirigiendo a programa_completado.html');
                window.location.href = '/programa_completado.html';
                return;
            }
        })
        .catch(error => {
            console.error('Error al verificar progreso:', error);
        });
});

const messagesDiv = document.getElementById("messages");
const userInput = document.getElementById("userInput");
let modoAudio = true;
let recognition = null;
let synthesis = window.speechSynthesis;
let sesionCompletada = false;
let sesionSeleccionada = 0;

// ========================================
// SPEECH RECOGNITION (Reconocimiento de voz)
// ========================================

if ("webkitSpeechRecognition" in window) {
    recognition = new webkitSpeechRecognition();
    recognition.lang = "es-ES";
    recognition.continuous = false;
    recognition.interimResults = true;

    recognition.onresult = function (event) {
        const transcript = event.results[0][0].transcript;
        if (event.results[0].isFinal) {
            enviarMensajeVoz(transcript);
        }
    };

    recognition.onerror = function (event) {
        console.error("Error de reconocimiento:", event.error);
        document.getElementById("micButton").classList.remove("recording");
    };
}

// ========================================
// TOGGLE MODO AUDIO
// ========================================

function toggleModoAudio() {
    modoAudio = !modoAudio;
    const toggleSwitch = document.getElementById("toggleSwitch");
    const audioToggle = document.getElementById("audioToggle");
    const inputText = document.getElementById("inputText");
    const inputAudio = document.getElementById("inputAudio");

    if (modoAudio) {
        toggleSwitch.classList.add("active");
        audioToggle.classList.add("active");
        inputText.classList.add("hidden");
        inputAudio.classList.remove("hidden");
    } else {
        toggleSwitch.classList.remove("active");
        audioToggle.classList.remove("active");
        inputText.classList.remove("hidden");
        inputAudio.classList.add("hidden");
        synthesis.cancel();
    }
}

// ========================================
// GRABACIÓN DE AUDIO
// ========================================

function startRecording() {
    if (sesionCompletada) {
        return;
    }

    if (!recognition) {
        alert("Tu navegador no soporta reconocimiento de voz.");
        return;
    }

    console.log("Iniciando grabación...");
    const micButton = document.getElementById("micButton");
    const micText = document.getElementById("micText");

    micButton.classList.add("recording");
    if (micText) {
        micText.textContent = "🎙️ Escuchando...";
    }

    recognition.start();
}

function stopRecording() {
    if (recognition) {
        console.log("Deteniendo grabación...");
        const micButton = document.getElementById("micButton");
        const micText = document.getElementById("micText");

        recognition.stop();
        micButton.classList.remove("recording");

        if (micText) {
            micText.textContent = "Mantén presionado";
        }
    }
}

function enviarMensajeVoz(texto) {
    agregarMensaje(texto, "user");
    enviarAlBackend(texto);
}

// ========================================
// ENVÍO DE MENSAJES
// ========================================

userInput.addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        enviarMensaje();
    }
});

function agregarMensaje(contenido, tipo) {
    const contenidoLimpio = contenido
        .replace(/\*\*/g, "")
        .replace(/\*/g, "");

    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${tipo}`;
    messageDiv.innerHTML = `
    <div class="message-content">
      <div class="message-sender">${tipo === "annie" ? "ANNIE" : "Tú"}</div>
      ${contenidoLimpio}
    </div>
  `;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

async function enviarMensaje() {
    if (sesionCompletada) {
        return;
    }

    const mensaje = userInput.value.trim();
    if (!mensaje) return;

    agregarMensaje(mensaje, "user");
    userInput.value = "";

    await enviarAlBackend(mensaje);
}

async function enviarAlBackend(mensaje) {
    agregarMensaje(
        '<span class="typing">ANNIE está escribiendo...</span>',
        "annie"
    );

    try {
        const userId = localStorage.getItem("user_id");

        const requestData = {
            user_id: userId,
            mensaje: mensaje
        };

        if (sesionSeleccionada > 0) {
            requestData.sesion_personalizada = sesionSeleccionada;
        }

        const response = await fetch("/session/message", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(requestData),
        });

        const data = await response.json();
        messagesDiv.removeChild(messagesDiv.lastChild);

        // Verificar si hay error del servidor
        if (!response.ok || data.error) {
            console.error("[ERROR] Respuesta del servidor:", data);
            agregarMensaje(
                data.error || "Hubo un error al procesar tu mensaje. Por favor, intenta de nuevo.",
                "annie"
            );
            return;
        }

        // Verificar que tengamos respuesta
        if (!data.respuesta) {
            console.error("[ERROR] Respuesta sin contenido:", data);
            agregarMensaje("Lo siento, hubo un problema al generar mi respuesta. ¿Puedes intentar de nuevo?", "annie");
            return;
        }

        agregarMensaje(data.respuesta, "annie");

        // Manejar fase pre-cierre (mensaje de empatía)
        if (data.fase === 'pre-cierre') {
            // Leer en voz alta el mensaje de empatía si está en modo audio
            if (modoAudio) {
                leerEnVozAlta(data.respuesta);
            }

            // Esperar 3 segundos y enviar automáticamente mensaje de continuación
            setTimeout(() => {
                enviarAlBackend("continuar");
            }, 3000);
            return;
        }

        if (data.fase === 'completado') {
            sesionCompletada = true;
            deshabilitarInputs();

            const sesionNumero = data.sesion_numero || 1;
            const encuentrosCompletados = data.sesiones_completadas || 1;

            setTimeout(() => {
                mostrarModalCompletado(sesionNumero, encuentrosCompletados);
            }, 1500);
        }

        if (modoAudio && !sesionCompletada) {
            leerEnVozAlta(data.respuesta);
        }
    } catch (error) {
        messagesDiv.removeChild(messagesDiv.lastChild);
        agregarMensaje("Error de conexión. Intenta de nuevo.", "annie");
    }
}

function deshabilitarInputs() {
    if (userInput) {
        userInput.disabled = true;
        userInput.placeholder = "Sesión completada";
    }

    const btnEnviar = document.querySelector('.input-group-text button');
    if (btnEnviar) {
        btnEnviar.disabled = true;
    }

    const micButton = document.getElementById("micButton");
    if (micButton) {
        micButton.disabled = true;
        micButton.style.opacity = "0.5";
        micButton.style.cursor = "not-allowed";
    }
}

// ========================================
// TEXT-TO-SPEECH (Lectura en voz alta)
// ========================================

function leerEnVozAlta(texto) {
    const textoLimpio = texto
        .replace(/[🎯💙✨🌸🧠📋📊✅🎉📈🆘💡🌟]/g, "")
        .replace(/\*\*/g, "")
        .replace(/\*/g, "")
        .replace(/---/g, "")
        .replace(/\[/g, "")
        .replace(/\]/g, "")
        .replace(/\s-\s/g, ", ")
        .replace(/^-\s/gm, "")
        .replace(/:\s*,/g, ":");

    const utterance = new SpeechSynthesisUtterance(textoLimpio);
    utterance.lang = "es-ES";
    utterance.rate = 1.1;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    const voices = synthesis.getVoices();
    const spanishVoice =
        voices.find(
            (voice) =>
                voice.lang.startsWith("es") &&
                voice.name.toLowerCase().includes("fem")
        ) || voices.find((voice) => voice.lang.startsWith("es"));

    if (spanishVoice) {
        utterance.voice = spanishVoice;
    }

    synthesis.speak(utterance);
}

if (synthesis.onvoiceschanged !== undefined) {
    synthesis.onvoiceschanged = () => { };
}

// ========================================
// ATAJOS DE TECLADO
// ========================================

document.addEventListener("keydown", function (e) {
    if (modoAudio && e.code === "Space" && e.target.tagName !== "INPUT" && !sesionCompletada) {
        e.preventDefault();
        const micButton = document.getElementById("micButton");
        if (!micButton.classList.contains("recording")) {
            startRecording();
        }
    }
});

document.addEventListener("keyup", function (e) {
    if (modoAudio && e.code === "Space" && e.target.tagName !== "INPUT") {
        e.preventDefault();
        stopRecording();
    }
});

// ========================================
// FUNCIONES DE PERFIL
// ========================================

function togglePerfil() {
    const menu = document.getElementById("perfilMenu");
    menu.classList.toggle("hidden");
}

document.addEventListener("click", function (e) {
    const perfil = document.querySelector(".perfil-container");
    const menu = document.getElementById("perfilMenu");
    if (perfil && !perfil.contains(e.target)) {
        menu.classList.add("hidden");
    }
});

async function cargarDatosUsuario() {
    const userId = localStorage.getItem("user_id");
    const nombre = localStorage.getItem("nombre");

    document.getElementById("userName").textContent = nombre || "Usuario";

    try {
        const response = await fetch(`/auth/user/${userId}`);
        const data = await response.json();

        if (response.ok) {
            document.getElementById("userEmail").textContent =
                data.email || "N/A";

            if (data.fecha_registro) {
                const fecha = new Date(data.fecha_registro);
                const opciones = {
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                };
                document.getElementById("userFecha").textContent =
                    fecha.toLocaleDateString("es-ES", opciones);
            }

            const encuentros = data.sesiones_completadas || 0;
            document.getElementById(
                "userProgreso"
            ).textContent = `${encuentros}/8 encuentros`;

            verificarAdmin(data.email);
        }
    } catch (error) {
        console.error("Error al cargar datos:", error);
        document.getElementById("userEmail").textContent = "Error";
        document.getElementById("userFecha").textContent = "Error";
    }
}

function verificarAdmin(email) {
    const adminSelector = document.getElementById("adminSelector");

    if (email === "test@annie.com") {
        adminSelector.classList.remove("hidden");

        const selector = document.getElementById("sesionSelector");
        selector.addEventListener("change", function () {
            sesionSeleccionada = parseInt(this.value);
            console.log(`Admin seleccionó sesión: ${sesionSeleccionada === 0 ? 'automática' : sesionSeleccionada}`);

            if (sesionSeleccionada > 0) {
                actualizarVistaPreviaSesion(sesionSeleccionada);
            }
        });
    }
}

function actualizarVistaPreviaSesion(sesionNum) {
    const titulos = {
        1: "Encuentro 1 - Atención: Escaneo corporal",
        2: "Encuentro 2 - Atención: Intensidad emocional",
        3: "Encuentro 3 - Atención: Registro diario",
        4: "Encuentro 4 - Atención: Patrones emocionales",
        5: "Encuentro 5 - Claridad: Vocabulario emocional",
        6: "Encuentro 6 - Claridad: Causas de emociones",
        7: "Encuentro 7 - Claridad: Diferenciación",
        8: "Encuentro 8 - Claridad: Integración",
        9: "Encuentro 9 - Reparación: Estrategias básicas",
        10: "Encuentro 10 - Reparación: Técnicas avanzadas",
        11: "Encuentro 11 - Reparación: Resiliencia",
        12: "Encuentro 12 - Reparación: Práctica integrada",
        13: "Encuentro 13 - Integración: Revisión completa",
        14: "Encuentro 14 - Integración: Aplicación real",
        15: "Encuentro 15 - Integración: Cierre y evaluación"
    };

    const descripciones = {
        1: "Aprenderás a identificar emociones y ubicarlas en tu cuerpo",
        2: "Medirás la intensidad de tus emociones en diferentes momentos",
        3: "Crearás un registro diario de tus estados emocionales",
        4: "Identificarás patrones emocionales recurrentes",
        5: "Ampliarás tu vocabulario para describir emociones",
        6: "Explorarás las causas profundas de tus emociones",
        7: "Aprenderás a diferenciar emociones similares",
        8: "Integrarás todo lo aprendido sobre claridad emocional",
        9: "Conocerás estrategias básicas para regular emociones",
        10: "Dominarás técnicas avanzadas de regulación emocional",
        11: "Desarrollarás resiliencia ante situaciones difíciles",
        12: "Practicarás todas las estrategias de reparación",
        13: "Revisarás todo lo aprendido en el programa",
        14: "Aplicarás tus habilidades a situaciones reales",
        15: "Cerrarás el programa y evaluarás tu progreso"
    };

    document.getElementById("modalTituloSesion").textContent = titulos[sesionNum] || `Encuentro ${sesionNum}`;
    document.getElementById("modalDescripcionSesion").textContent = descripciones[sesionNum] || "Descripción no disponible";
}

function irDashboard() {
    // Mostrar el modal de bienvenida (dashboard) sin salir de la página
    cargarModal().then(() => {
        document.getElementById("modalBienvenida").classList.remove("hidden");
    });
}

function cerrarSesion() {
    synthesis.cancel();
    localStorage.clear();
    // Usar replace() para que no pueda volver atrás con el botón del navegador
    window.location.replace("/");
}

// ========================================
// MODAL DE BIENVENIDA
// ========================================

async function cargarModal() {
    const userId = localStorage.getItem("user_id");
    const nombre = localStorage.getItem("nombre");

    document.getElementById("modalNombre").textContent =
        nombre || "Usuario";

    try {
        const response = await fetch(`/tmms/check/${userId}`);
        const data = await response.json();

        if (data.tiene_test_inicial) {
            const puntajes = data.puntajes_iniciales;

            const atencionPct = (puntajes.atencion / 40) * 100;
            const claridadPct = (puntajes.claridad / 40) * 100;
            const reparacionPct = (puntajes.reparacion / 40) * 100;

            setTimeout(() => {
                document.getElementById("modalAtencion").style.width =
                    atencionPct + "%";
                document.getElementById("modalClaridad").style.width =
                    claridadPct + "%";
                document.getElementById("modalReparacion").style.width =
                    reparacionPct + "%";
            }, 300);

            document.getElementById("modalAtencionVal").textContent =
                puntajes.atencion + "/40";
            document.getElementById("modalClaridadVal").textContent =
                puntajes.claridad + "/40";
            document.getElementById("modalReparacionVal").textContent =
                puntajes.reparacion + "/40";

            const encuentrosCompletados = data.sesiones_completadas || 0;
            const progresoTotal = (encuentrosCompletados / 8) * 100;

            setTimeout(() => {
                document.getElementById("modalProgreso").style.width =
                    progresoTotal + "%";
                document.getElementById("modalProgreso").textContent =
                    Math.round(progresoTotal) + "%";
            }, 500);

            document.getElementById(
                "modalProgresoTexto"
            ).textContent = `${encuentrosCompletados}/8 encuentros`;

            // Actualizar título y descripción del encuentro SIGUIENTE
            const siguienteEncuentro = encuentrosCompletados + 1;
            actualizarVistaPreviaSesion(siguienteEncuentro);

            // Actualizar header con el encuentro actual
            const semanas = {
                1: "Semana 1: Atención Emocional",
                2: "Semana 1: Atención Emocional",
                3: "Semana 2: Claridad Emocional",
                4: "Semana 2: Claridad Emocional",
                5: "Semana 3: Reparación Emocional",
                6: "Semana 3: Reparación Emocional",
                7: "Semana 4: Integración",
                8: "Semana 4: Integración"
            };
            document.getElementById("encuentro-info").textContent =
                `Encuentro ${siguienteEncuentro}/8 - ${semanas[siguienteEncuentro] || 'Programa ANNIE'}`;
        }
    } catch (error) {
        console.error("Error al cargar modal:", error);
    }
}

function cerrarModal() {
    // Cuando presiona "Comenzar Encuentro" en el dashboard
    document.getElementById("modalBienvenida").classList.add("hidden");

    // Verificar si ya hay mensajes en el chat actual
    const messagesDiv = document.getElementById("messages");
    const hayMensajesActuales = messagesDiv && messagesDiv.children.length > 0;

    if (hayMensajesActuales) {
        // Ya hay una sesión activa, solo cerrar el modal y volver al chat
        console.log("[DASHBOARD] Sesión activa detectada, volviendo al chat");
        return;
    }

    // No hay sesión activa, verificar historial para mostrar modal de continuar/reiniciar
    verificarHistorialParaIniciar();
}

// Función: Verificar historial AL CARGAR LA PÁGINA (solo cargar datos del dashboard)
async function verificarHistorialInicial() {
    console.log("[DASHBOARD] Cargando datos del dashboard...");
    // Solo cargar los datos del modal de bienvenida (dashboard)
    await cargarModal();
    // El modal ya está visible por defecto en el HTML
}

// Nueva función: Verificar historial CUANDO PRESIONA "Comenzar Encuentro"
async function verificarHistorialParaIniciar() {
    const userId = localStorage.getItem("user_id");

    try {
        console.log("[HISTORIAL] Verificando si hay sesión en progreso...");
        const response = await fetch(`/session/history?user_id=${userId}`);
        const data = await response.json();

        if (data.mensajes && data.mensajes.length > 0) {
            // Si la sesión está completada, iniciar nueva sesión directamente
            if (data.sesion_completada) {
                console.log("[HISTORIAL] Sesión anterior completada - iniciando nueva sesión");
                cargarBienvenidaChat();
            } else {
                // Hay historial incompleto - mostrar modal de continuar/reiniciar
                console.log(`[HISTORIAL] ${data.total} mensajes previos encontrados (sesión incompleta) - mostrando modal continuar/reiniciar`);
                mostrarModalContinuar();
            }
        } else {
            // No hay historial - iniciar sesión directamente
            console.log("[HISTORIAL] No hay mensajes previos, iniciando nueva sesión");
            cargarBienvenidaChat();
        }
    } catch (error) {
        console.error("[HISTORIAL] Error al cargar historial:", error);
        // Si falla, iniciar sesión nueva
        cargarBienvenidaChat();
    }
}


function mostrarModalContinuar() {
    document.getElementById("modalContinuar").classList.remove("hidden");
}

async function continuarSesion() {
    // Cerrar modal
    document.getElementById("modalContinuar").classList.add("hidden");

    // Cargar historial
    const userId = localStorage.getItem("user_id");
    const response = await fetch(`/session/history?user_id=${userId}`);
    const data = await response.json();

    data.mensajes.forEach(msg => {
        if (msg.usuario) {
            agregarMensaje(msg.usuario, "user");
        }
        if (msg.annie) {
            agregarMensaje(msg.annie, "annie");
        }
    });

    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

async function reiniciarSesion() {
    // Cerrar AMBOS modales para evitar conflictos
    document.getElementById("modalContinuar").classList.add("hidden");
    document.getElementById("modalBienvenida").classList.add("hidden");

    // Llamar endpoint de reset
    const userId = localStorage.getItem("user_id");

    try {
        // Si no hay sesión seleccionada, obtener la sesión actual del usuario
        let sesionAResetear = sesionSeleccionada;

        if (!sesionSeleccionada || sesionSeleccionada === 0) {
            // Consultar progreso del usuario para saber qué sesión resetear
            const userResponse = await fetch(`/auth/user/${userId}`);
            const userData = await userResponse.json();
            sesionAResetear = (userData.sesiones_completadas || 0) + 1;
        }

        console.log(`[RESET] Reseteando sesión ${sesionAResetear} para usuario ${userId}`);

        const response = await fetch("/session/reset", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: userId,
                sesion_numero: sesionAResetear
            })
        });

        const data = await response.json();
        console.log("[RESET] Respuesta:", data);

        if (!response.ok) {
            console.error("[RESET] Error al resetear:", data);
            alert("Error al reiniciar sesión. Intenta de nuevo.");
            return;
        }

        console.log("[RESET] Sesión reseteada correctamente, iniciando nueva...");

        // Iniciar sesión nueva DIRECTAMENTE (sin verificar historial de nuevo)
        cargarBienvenidaChat();
    } catch (error) {
        console.error("[RESET] Error al llamar endpoint:", error);
        alert("Error de conexión. Intenta de nuevo.");
    }
}

function cargarBienvenidaChat() {
    const userId = localStorage.getItem("user_id");

    agregarMensaje(
        '<span class="typing">ANNIE está preparando tu encuentro...</span>',
        "annie"
    );

    const requestData = {
        user_id: userId,
        mensaje: "__INICIO__"
    };

    if (sesionSeleccionada > 0) {
        requestData.sesion_personalizada = sesionSeleccionada;
    }

    fetch("/session/message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestData),
    })
        .then((response) => response.json())
        .then((data) => {
            messagesDiv.removeChild(messagesDiv.lastChild);
            agregarMensaje(data.respuesta, "annie");
            if (modoAudio) {
                leerEnVozAlta(data.respuesta);
            }
        })
        .catch((error) => {
            messagesDiv.removeChild(messagesDiv.lastChild);
            agregarMensaje("Error al cargar encuentro.", "annie");
        });
}

// ========================================
// MODAL DE SESIÓN COMPLETADA
// ========================================

function mostrarModalCompletado(sesionNumero, encuentrosCompletados) {
    document.getElementById("completadoSesion").textContent =
        `Encuentro #${sesionNumero}`;
    document.getElementById("completadoProgreso").textContent =
        `${encuentrosCompletados}/8 encuentros`;

    document.getElementById("modalCompletado").classList.remove("hidden");
    synthesis.cancel();
}

function finalizarSesion() {
    // Esta función ya no se usa directamente, se reemplazó por volverAlDashboard() y cerrarSesionCompleta()
    window.location.replace("/");
}

async function volverAlDashboard() {
    // Detener cualquier audio en reproducción
    synthesis.cancel();

    // Cerrar modal de completado
    document.getElementById("modalCompletado").classList.add("hidden");

    // Recargar datos del usuario para tener el progreso actualizado
    await cargarDatosUsuario();

    // Cargar datos del modal de bienvenida (dashboard) con progreso actualizado
    await cargarModal();

    // Limpiar el chat para que esté listo para una nueva sesión
    const messagesDiv = document.getElementById("messages");
    messagesDiv.innerHTML = "";

    // Mostrar el dashboard
    document.getElementById("modalBienvenida").classList.remove("hidden");

    console.log("[COMPLETADO] Volviendo al dashboard con progreso actualizado");
}

function cerrarSesionCompleta() {
    // Detener cualquier audio en reproducción
    synthesis.cancel();

    // Cerrar modal de completado primero
    document.getElementById("modalCompletado").classList.add("hidden");

    // Limpiar localStorage y redirigir al login
    localStorage.clear();
    window.location.replace("/");
}

// ========================================
// INICIALIZACIÓN AL CARGAR LA PÁGINA
// ========================================

window.addEventListener("DOMContentLoaded", function () {
    const userId = localStorage.getItem("user_id");

    if (!userId) {
        alert("No se encontró usuario. Redirigiendo a login...");
        window.location.href = "/";
        return;
    }

    // PRIMERO verificar si hay historial para mostrar modal de continuar/reiniciar
    verificarHistorialInicial();
    cargarDatosUsuario();

    // 🎤 EVENT LISTENERS PARA BOTÓN MICRÓFONO (DESKTOP + MÓVIL)
    const micButton = document.getElementById("micButton");

    if (micButton) {
        // Desktop: mousedown/mouseup
        micButton.addEventListener('mousedown', function (e) {
            e.preventDefault();
            startRecording();
        });

        micButton.addEventListener('mouseup', function (e) {
            e.preventDefault();
            stopRecording();
        });

        // Móvil: touchstart/touchend
        micButton.addEventListener('touchstart', function (e) {
            e.preventDefault();
            startRecording();
        });

        micButton.addEventListener('touchend', function (e) {
            e.preventDefault();
            stopRecording();
        });

        console.log("Event listeners del micrófono configurados correctamente");
    }

    // 🔇 FUNCIÓN HELPER: Detener todo el audio
    function detenerTodoElAudio() {
        if (synthesis) {
            synthesis.cancel();
        }
        if (recognition) {
            recognition.stop();
        }
    }

    // 🔇 DETENER AUDIO AL SALIR DE LA PÁGINA
    window.addEventListener('beforeunload', detenerTodoElAudio);

    // 🔇 DETENER AUDIO AL USAR BOTÓN ATRÁS/ADELANTE
    window.addEventListener('pagehide', detenerTodoElAudio);

    // 🔇 DETENER AUDIO AL CAMBIAR DE PESTAÑA
    document.addEventListener('visibilitychange', function () {
        if (document.hidden) {
            detenerTodoElAudio();
        }
    });

    // 🔇 DETENER AUDIO AL NAVEGAR CON BOTONES DEL NAVEGADOR
    window.addEventListener('popstate', detenerTodoElAudio);
});