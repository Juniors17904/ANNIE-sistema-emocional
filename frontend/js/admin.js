// Panel de Administración ANNIE - Random Forest
let filtroActual = 'TODOS';

// Función helper para formatear sentiment
function formatearSentiment(score) {
    if (!score && score !== 0) return 'N/A';

    const valor = parseFloat(score);
    let etiqueta, color, bgColor;

    if (valor < 0.40) {
        etiqueta = 'NEGATIVO';
        color = '#721c24';
        bgColor = '#f8d7da';
    } else if (valor < 0.65) {
        etiqueta = 'NEUTRAL';
        color = '#856404';
        bgColor = '#fff3cd';
    } else {
        etiqueta = 'POSITIVO';
        color = '#155724';
        bgColor = '#d4edda';
    }

    return `<div style="display: flex; align-items: center; gap: 6px;">
        <span style="font-weight: 600; color: #4a5568; font-size: 12px;">${valor.toFixed(2)}</span>
        <span style="display: inline-block; padding: 4px 8px; border-radius: 4px; font-weight: 600; font-size: 11px; color: ${color}; background-color: ${bgColor};">${etiqueta}</span>
    </div>`;
}

// Cargar datos al iniciar
document.addEventListener('DOMContentLoaded', function() {
    cargarEstadisticas();
    cargarUsuarios();

    // Recargar cada 30 segundos
    setInterval(() => {
        cargarEstadisticas();
        cargarUsuarios();
    }, 30000);
});

// Cargar estadísticas generales
async function cargarEstadisticas() {
    try {
        const response = await fetch('/admin/api/stats', {
            credentials: 'include'
        });

        // Si no está autenticado, redirigir a login principal
        if (response.status === 401) {
            window.location.href = '/';
            return;
        }

        const result = await response.json();

        if (result.status === 'success') {
            const data = result.data;
            document.getElementById('total-usuarios').textContent = data.total_usuarios;
            document.getElementById('usuarios-critico').textContent = data.usuarios_critico;
            document.getElementById('usuarios-alto').textContent = data.usuarios_alto;
            document.getElementById('usuarios-moderado').textContent = data.usuarios_moderado;
            document.getElementById('usuarios-bajo').textContent = data.usuarios_bajo;
        }
    } catch (error) {
        console.error('Error cargando estadísticas:', error);
    }
}

// Cargar lista de usuarios
async function cargarUsuarios() {
    try {
        const response = await fetch(`/admin/api/usuarios?riesgo=${filtroActual}`, {
            credentials: 'include'
        });
        const result = await response.json();

        if (result.status === 'success') {
            mostrarUsuarios(result.data);
        }
    } catch (error) {
        console.error('Error cargando usuarios:', error);
        document.getElementById('usuarios-tbody').innerHTML = `
            <tr>
                <td colspan="8" class="loading">Error cargando datos</td>
            </tr>
        `;
    }
}

// Mostrar usuarios en la tabla
function mostrarUsuarios(usuarios) {
    const tbody = document.getElementById('usuarios-tbody');

    if (usuarios.length === 0) {
        const mensaje = filtroActual === 'TODOS'
            ? '📊 No hay usuarios con actividad registrada todavía.<br><small style="color: #999;">Los usuarios aparecerán aquí cuando completen su primera sesión.</small>'
            : 'No hay usuarios con ese filtro';
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="loading">${mensaje}</td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = usuarios.map(usuario => {
        const riskClass = usuario.risk_level.toLowerCase().replace('í', 'i');
        const alertIcon = usuario.alerta_admin ? '🔔' : '';

        // Formatear fecha de predicción
        const fechaPred = new Date(usuario.fecha_prediccion);
        const ahora = new Date();
        const diffMs = ahora - fechaPred;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHoras = Math.floor(diffMs / 3600000);
        const diffDias = Math.floor(diffMs / 86400000);

        let tiempoTexto;
        if (diffMins < 1) {
            tiempoTexto = 'Ahora';
        } else if (diffMins < 60) {
            tiempoTexto = `Hace ${diffMins} min`;
        } else if (diffHoras < 24) {
            tiempoTexto = `Hace ${diffHoras}h`;
        } else {
            tiempoTexto = `Hace ${diffDias}d`;
        }

        return `
            <tr ${usuario.alerta_admin ? 'style="background: #fff3e0;"' : ''}>
                <td>${usuario.id}</td>
                <td>${usuario.nombre} ${alertIcon}</td>
                <td>
                    <span class="risk-badge risk-${riskClass}">
                        ${usuario.risk_level}
                    </span>
                </td>
                <td>${usuario.probability}%</td>
                <td style="max-width: 200px; overflow: hidden; text-overflow: ellipsis;">${usuario.ultimo_mensaje}</td>
                <td>${usuario.dias_sin_conectar} días</td>
                <td style="font-size: 0.9em; color: #666;">${tiempoTexto}</td>
                <td>
                    <button class="btn-ver-detalles" onclick="verDetalles(${usuario.id})">
                        Ver Detalles
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

// Filtrar por nivel de riesgo
function filtrarPorRiesgo(riesgo) {
    filtroActual = riesgo;

    // Actualizar botones
    document.querySelectorAll('.btn-filter').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');

    // Recargar usuarios
    cargarUsuarios();
}

// Ver detalles de usuario
async function verDetalles(userId) {
    try {
        const response = await fetch(`/admin/api/usuario/${userId}/detalles`, {
            credentials: 'include'
        });
        const result = await response.json();

        if (result.status === 'success') {
            mostrarModalDetalles(result.data);
        }
    } catch (error) {
        console.error('Error cargando detalles:', error);
        alert('Error al cargar los detalles del usuario');
    }
}

// Mostrar modal con detalles
function mostrarModalDetalles(detalles) {
    const contenido = document.getElementById('detalles-contenido');

    contenido.innerHTML = `
        <div style="padding: 20px;">
            <h3>👤 ${detalles.usuario.nombre}</h3>
            <p><strong>Email:</strong> ${detalles.usuario.email}</p>
            <p><strong>Fecha de registro:</strong> ${detalles.usuario.fecha_registro}</p>
            <p><strong>Sesiones completadas:</strong> ${detalles.usuario.sesiones_completadas}/8</p>

            ${detalles.tmms ? `
            <hr style="margin: 20px 0;">
            <h4>📊 Test TMMS-24</h4>

            <div style="background: #f0f4f8; padding: 15px; border-radius: 8px; margin: 10px 0;">
                <h5 style="color: #4a5568; margin-bottom: 10px;">📝 Test Inicial</h5>
                ${detalles.tmms.inicial ? `
                    <p style="margin: 5px 0;"><strong>Atención:</strong> ${detalles.tmms.inicial.atencion}/40</p>
                    <p style="margin: 5px 0;"><strong>Claridad:</strong> ${detalles.tmms.inicial.claridad}/40</p>
                    <p style="margin: 5px 0;"><strong>Reparación:</strong> ${detalles.tmms.inicial.reparacion}/40</p>
                ` : '<p style="color: #999;"><em>No completado</em></p>'}
            </div>

            <div style="background: #f0f4f8; padding: 15px; border-radius: 8px; margin: 10px 0;">
                <h5 style="color: #4a5568; margin-bottom: 10px;">✅ Test Final</h5>
                ${detalles.tmms.final ? `
                    <p style="margin: 5px 0;"><strong>Atención:</strong> ${detalles.tmms.final.atencion}/40</p>
                    <p style="margin: 5px 0;"><strong>Claridad:</strong> ${detalles.tmms.final.claridad}/40</p>
                    <p style="margin: 5px 0;"><strong>Reparación:</strong> ${detalles.tmms.final.reparacion}/40</p>
                ` : '<p style="color: #999;"><em>Pendiente (se realiza al completar las 8 sesiones)</em></p>'}
            </div>

            ${detalles.tmms.inicial && detalles.tmms.final ? `
            <div style="background: #f0f4f8; padding: 15px; border-radius: 8px; margin: 10px 0; border-left: 4px solid ${
                (detalles.tmms.final.atencion - detalles.tmms.inicial.atencion) +
                (detalles.tmms.final.claridad - detalles.tmms.inicial.claridad) +
                (detalles.tmms.final.reparacion - detalles.tmms.inicial.reparacion) > 0 ? '#27ae60' : '#e74c3c'
            };">
                <h5 style="color: #4a5568; margin-bottom: 10px;">${
                    (detalles.tmms.final.atencion - detalles.tmms.inicial.atencion) +
                    (detalles.tmms.final.claridad - detalles.tmms.inicial.claridad) +
                    (detalles.tmms.final.reparacion - detalles.tmms.inicial.reparacion) > 0 ? '📈' : '📉'
                } Cambio por Dimensión</h5>
                ${(() => {
                    const deltaAtencion = detalles.tmms.final.atencion - detalles.tmms.inicial.atencion;
                    const deltaClaridad = detalles.tmms.final.claridad - detalles.tmms.inicial.claridad;
                    const deltaReparacion = detalles.tmms.final.reparacion - detalles.tmms.inicial.reparacion;
                    const pctAtencion = ((deltaAtencion / detalles.tmms.inicial.atencion) * 100).toFixed(1);
                    const pctClaridad = ((deltaClaridad / detalles.tmms.inicial.claridad) * 100).toFixed(1);
                    const pctReparacion = ((deltaReparacion / detalles.tmms.inicial.reparacion) * 100).toFixed(1);

                    return `
                        <p style="margin: 5px 0;"><strong>Atención:</strong> ${detalles.tmms.inicial.atencion} → ${detalles.tmms.final.atencion} <span style="color: ${deltaAtencion >= 0 ? '#27ae60' : '#e74c3c'}; font-weight: bold;">(${deltaAtencion >= 0 ? '+' : ''}${deltaAtencion}, ${pctAtencion}%)</span></p>
                        <p style="margin: 5px 0;"><strong>Claridad:</strong> ${detalles.tmms.inicial.claridad} → ${detalles.tmms.final.claridad} <span style="color: ${deltaClaridad >= 0 ? '#27ae60' : '#e74c3c'}; font-weight: bold;">(${deltaClaridad >= 0 ? '+' : ''}${deltaClaridad}, ${pctClaridad}%)</span></p>
                        <p style="margin: 5px 0;"><strong>Reparación:</strong> ${detalles.tmms.inicial.reparacion} → ${detalles.tmms.final.reparacion} <span style="color: ${deltaReparacion >= 0 ? '#27ae60' : '#e74c3c'}; font-weight: bold;">(${deltaReparacion >= 0 ? '+' : ''}${deltaReparacion}, ${pctReparacion}%)</span></p>
                    `;
                })()}
            </div>
            ` : ''}
            ` : '<p><em>Sin evaluación TMMS-24</em></p>'}

            ${detalles.kpis ? `
            <hr style="margin: 30px 0; border: 2px solid #4a5568;">
            <h3 style="color: #4a5568; text-align: center; margin: 20px 0;">📈 EVOLUCIÓN DEL USUARIO</h3>

            <!-- KPIs Resumidos -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0;">
                ${generarTarjetasKPI(detalles.kpis)}
            </div>

            <!-- Gráfico de Evolución del Riesgo -->
            ${detalles.evolucion_riesgo && detalles.evolucion_riesgo.length > 0 ? `
            <div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h4 style="color: #4a5568; margin-bottom: 15px;">📉 Evolución del Riesgo ML (Por Sesión)</h4>
                <canvas id="evolucionChart" style="max-height: 250px;"></canvas>
            </div>
            ` : ''}

            <!-- Comparación Radar Pre-Post TMMS -->
            ${detalles.tmms && detalles.tmms.inicial ? `
            <div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h4 style="color: #4a5568; text-align: center; margin-bottom: 20px;">🎯 Comparación TMMS-24: Pre vs Post</h4>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div>
                        <h5 style="text-align: center; color: #e74c3c;">📝 Test Inicial</h5>
                        <canvas id="radarPreChart" style="max-height: 250px;"></canvas>
                    </div>
                    <div>
                        <h5 style="text-align: center; color: #27ae60;">✅ Test Final</h5>
                        <canvas id="radarPostChart" style="max-height: 250px;"></canvas>
                    </div>
                </div>
            </div>
            ` : ''}

            <hr style="margin: 30px 0; border: 2px solid #4a5568;">
            ` : ''}

            ${detalles.features_radar ? `
            <hr style="margin: 20px 0;">
            <h4 style="color: #4a5568;">🕸️ Perfil de Riesgo ML (4 Categorías)</h4>
            <div style="background: white; padding: 20px; border-radius: 10px; margin: 15px 0;">
                <canvas id="radarChart" style="max-height: 300px;"></canvas>
            </div>

            <details style="margin: 15px 0;">
                <summary style="cursor: pointer; padding: 10px; background: #f0f4f8; border-radius: 5px; font-weight: 600; color: #4a5568;">
                    🔬 Ver 16 Features Detallados ▼
                </summary>
                <div style="margin-top: 10px; background: white; padding: 15px; border-radius: 8px;">
                    <table style="width: 100%; font-size: 12px; border-collapse: collapse;">
                        <thead>
                            <tr style="background: #4a5568; color: white;">
                                <th style="padding: 8px; text-align: left; width: 18%;">Feature</th>
                                <th style="padding: 8px; text-align: center; width: 10%;">Valor</th>
                                <th style="padding: 8px; text-align: center; width: 8%;">Estado</th>
                                <th style="padding: 8px; text-align: left; width: 64%;">Descripción</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${generarFilasFeatures(detalles.features_detallados)}
                        </tbody>
                    </table>
                </div>
            </details>
            ` : ''}

            <hr style="margin: 20px 0;">
            <h4 style="color: #4a5568;">🎯 Predicciones Recientes (Random Forest)</h4>
            <div style="max-height: 200px; overflow-y: auto;">
                <table style="width: 100%; font-size: 14px;">
                    <thead>
                        <tr style="background: #4a5568; color: white;">
                            <th style="padding: 8px;">Fecha</th>
                            <th>Riesgo</th>
                            <th>Prob.</th>
                            <th>Sentiment</th>
                            <th>Palabras Crisis</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${detalles.predicciones_recientes.map(p => `
                            <tr>
                                <td style="padding: 8px;">${p.fecha}</td>
                                <td><span class="risk-badge risk-${p.risk_level.toLowerCase()}">${p.risk_level}</span></td>
                                <td>${p.probability}%</td>
                                <td>${formatearSentiment(p.sentiment_score)}</td>
                                <td>${p.palabras_crisis}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>

            <hr style="margin: 20px 0;">
            <h4>💬 Mensajes Recientes</h4>
            <div style="max-height: 200px; overflow-y: auto;">
                ${detalles.sesiones_recientes.map(s => `
                    <div style="background: #f9f9f9; padding: 10px; margin: 10px 0; border-radius: 8px;">
                        <small style="color: #666;">${s.fecha} - Sesión ${s.sesion_numero}, Ejercicio ${s.ejercicio_numero}</small>
                        <p style="margin: 5px 0;">${s.mensaje || '<em>Sin mensaje</em>'}</p>
                        <small>
                            ${s.emocion ? `Emoción: ${s.emocion}` : ''}
                            ${s.sentiment_score ? `| Sentiment: ${s.sentiment_score}` : ''}
                        </small>
                    </div>
                `).join('')}
            </div>

            <hr style="margin: 20px 0;">
            <button class="btn-ver-detalles" onclick="marcarRevisado(${detalles.usuario.id})" style="width: 100%; padding: 15px;">
                ✅ Marcar como Revisado
            </button>
        </div>
    `;

    document.getElementById('modal-detalles').style.display = 'block';

    // Crear gráficos después de que el modal se muestre
    setTimeout(() => {
        // Gráfico de evolución del riesgo
        if (detalles.evolucion_riesgo && detalles.evolucion_riesgo.length > 0) {
            crearGraficoEvolucion(detalles.evolucion_riesgo, detalles.usuario.nombre);
        }

        // Gráficos radar Pre-Post TMMS
        if (detalles.tmms && detalles.tmms.inicial) {
            crearGraficosComparacionTMMS(detalles.tmms, detalles.usuario.nombre);
        }

        // Gráfico radar actual (4 categorías)
        if (detalles.features_radar) {
            crearGraficoRadar(detalles.features_radar, detalles.usuario.nombre);
        }
    }, 100);
}

// Función para generar filas de la tabla de features detallados
function generarFilasFeatures(features) {
    if (!features) return '<tr><td colspan="4">No hay datos disponibles</td></tr>';

    const featuresInfo = [
        // TMMS
        {
            key: 'tmms_atencion',
            nombre: 'TMMS Atención',
            rango: [0, 40],
            invertido: false,
            unidad: '/40',
            descripcion: 'Capacidad de identificar emociones propias'
        },
        {
            key: 'tmms_claridad',
            nombre: 'TMMS Claridad',
            rango: [0, 40],
            invertido: false,
            unidad: '/40',
            descripcion: 'Habilidad para comprender emociones'
        },
        {
            key: 'tmms_reparacion',
            nombre: 'TMMS Reparación',
            rango: [0, 40],
            invertido: false,
            unidad: '/40',
            descripcion: 'Capacidad de regular emociones negativas (peso 23.9%)'
        },
        // Sentiment
        {
            key: 'sentiment_score',
            nombre: 'Sentiment Actual',
            rango: [-1, 1],
            invertido: false,
            unidad: '',
            descripcion: 'Estado anímico del último mensaje'
        },
        {
            key: 'sentiment_cambio',
            nombre: 'Cambio Sentiment',
            rango: [-1, 1],
            invertido: false,
            unidad: '',
            descripcion: 'Cambio de ánimo vs mensaje anterior'
        },
        {
            key: 'sentiment_media_3d',
            nombre: 'Media Sentiment (3d)',
            rango: [-1, 1],
            invertido: false,
            unidad: '',
            descripcion: 'Promedio de ánimo últimos 3 días (peso 26.2%)'
        },
        {
            key: 'sentiment_min_3d',
            nombre: 'Mín Sentiment (3d)',
            rango: [-1, 1],
            invertido: false,
            unidad: '',
            descripcion: 'Peor momento emocional en 3 días'
        },
        {
            key: 'sentiment_deterioro_3d',
            nombre: 'Deterioro Sentiment',
            rango: [-1, 1],
            invertido: true,
            unidad: '',
            descripcion: 'Tendencia de empeoramiento emocional'
        },
        // Mensajes
        {
            key: 'longitud_mensaje',
            nombre: 'Longitud Mensaje',
            rango: [0, 500],
            invertido: false,
            unidad: ' chars',
            descripcion: 'Caracteres del último mensaje'
        },
        {
            key: 'longitud_cambio',
            nombre: 'Cambio Longitud',
            rango: [-100, 100],
            invertido: false,
            unidad: '',
            descripcion: 'Diferencia de longitud vs anterior'
        },
        {
            key: 'longitud_media_3d',
            nombre: 'Media Longitud (3d)',
            rango: [0, 500],
            invertido: false,
            unidad: ' chars',
            descripcion: 'Promedio de longitud últimos 3 días'
        },
        // Crisis
        {
            key: 'palabras_crisis',
            nombre: 'Palabras Crisis',
            rango: [0, 10],
            invertido: true,
            unidad: '',
            descripcion: 'Palabras de riesgo suicida detectadas'
        },
        {
            key: 'palabras_crisis_sum_3d',
            nombre: 'Sum Crisis (3d)',
            rango: [0, 30],
            invertido: true,
            unidad: '',
            descripcion: 'Total palabras crisis en 3 días'
        },
        // Comportamiento
        {
            key: 'dias_sin_conectar',
            nombre: 'Días Sin Conectar',
            rango: [0, 30],
            invertido: true,
            unidad: ' días',
            descripcion: 'Tiempo sin actividad en el sistema'
        },
        {
            key: 'respuestas_cortas_consecutivas',
            nombre: 'Respuestas Cortas',
            rango: [0, 10],
            invertido: true,
            unidad: '',
            descripcion: 'Mensajes cortos seguidos (<20 chars)'
        },
        // Temporal
        {
            key: 'dia',
            nombre: 'Día de la Semana',
            rango: [0, 6],
            invertido: false,
            unidad: '',
            descripcion: 'Día de la semana (0=lun, 6=dom)'
        }
    ];

    return featuresInfo.map(info => {
        const valor = features[info.key] !== undefined ? features[info.key] : 0;
        const barraHTML = generarBarraProgreso(valor, info.rango, info.invertido, info.key);

        return `
            <tr style="border-bottom: 1px solid #eee;">
                <td style="padding: 10px; font-weight: 600;">${info.nombre}</td>
                <td style="padding: 10px; text-align: center; font-weight: 700; font-size: 14px;">${valor}${info.unidad}</td>
                <td style="padding: 10px;">${barraHTML}</td>
                <td style="padding: 10px; color: #555; line-height: 1.4;">${info.descripcion}</td>
            </tr>
        `;
    }).join('');
}

// Función para generar barra de progreso visual
function generarBarraProgreso(valor, rango, invertido, key) {
    const [min, max] = rango;

    // Calcular porcentaje (0-100)
    let porcentaje = ((valor - min) / (max - min)) * 100;
    porcentaje = Math.max(0, Math.min(100, porcentaje)); // Clamp entre 0-100

    // Si es invertido, invertir el porcentaje para el color
    const porcentajeColor = invertido ? 100 - porcentaje : porcentaje;

    // Determinar color según el porcentaje
    let color;
    if (porcentajeColor >= 70) color = '#27ae60'; // Verde
    else if (porcentajeColor >= 40) color = '#f39c12'; // Amarillo/Naranja
    else color = '#e74c3c'; // Rojo

    // Para sentiment, usar un estilo especial (barra con punto medio)
    if (key.includes('sentiment')) {
        // Convertir de -1/+1 a 0-100 para visualización
        const porcentajeSentiment = ((valor + 1) / 2) * 100;
        let colorSentiment;

        if (valor >= 0.2) colorSentiment = '#27ae60'; // Positivo
        else if (valor >= -0.2) colorSentiment = '#95a5a6'; // Neutral
        else colorSentiment = '#e74c3c'; // Negativo

        return `
            <div style="position: relative; width: 100%; height: 20px; background: #ecf0f1; border-radius: 4px; overflow: hidden;">
                <div style="position: absolute; left: 50%; width: 2px; height: 100%; background: #34495e; z-index: 1;"></div>
                <div style="width: ${porcentajeSentiment}%; height: 100%; background: ${colorSentiment}; transition: width 0.3s;"></div>
            </div>
        `;
    }

    // Barra normal para otros features
    return `
        <div style="width: 100%; height: 20px; background: #ecf0f1; border-radius: 4px; overflow: hidden;">
            <div style="width: ${porcentaje}%; height: 100%; background: ${color}; transition: width 0.3s;"></div>
        </div>
    `;
}


// Variable global para almacenar el gráfico
let radarChartInstance = null;

// Función para crear el gráfico radar (4 categorías - sin Temporal ni Comportamiento)
function crearGraficoRadar(features, nombreUsuario) {
    const canvas = document.getElementById('radarChart');
    if (!canvas) return;

    // Destruir gráfico anterior si existe
    if (radarChartInstance) {
        radarChartInstance.destroy();
    }

    const ctx = canvas.getContext('2d');

    radarChartInstance = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: [
                'TMMS\nInteligencia Emocional',
                'Sentiment\nEstado Anímico',
                'Mensajes\nComunicación',
                'Palabras de\nRiesgo'
            ],
            datasets: [{
                label: nombreUsuario,
                data: [
                    features.tmms,
                    features.sentiment,
                    features.mensajes,
                    features.crisis
                ],
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                borderColor: 'rgb(75, 192, 192)',
                borderWidth: 2,
                pointBackgroundColor: 'rgb(75, 192, 192)',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: 'rgb(75, 192, 192)',
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    min: 0,
                    ticks: {
                        stepSize: 25,
                        callback: function(value) {
                            return value + '%';
                        }
                    },
                    pointLabels: {
                        font: {
                            size: 11,
                            weight: 'bold'
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.parsed.r.toFixed(1) + '% - ' + context.label;
                        }
                    }
                }
            }
        }
    });
}

// Función para generar tarjetas KPI
function generarTarjetasKPI(kpis) {
    const tarjetas = [];

    // TMMS Mejora
    if (kpis.delta_tmms !== null && kpis.delta_tmms !== undefined) {
        const icono = kpis.delta_tmms > 0 ? '📈' : (kpis.delta_tmms < 0 ? '📉' : '➖');
        const color = kpis.delta_tmms > 0 ? '#27ae60' : (kpis.delta_tmms < 0 ? '#e74c3c' : '#95a5a6');
        tarjetas.push(`
            <div style="background: white; padding: 15px; border-radius: 8px; border-left: 4px solid ${color}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <div style="font-size: 12px; color: #666; margin-bottom: 5px;">🎯 Mejora TMMS</div>
                <div style="font-size: 24px; font-weight: bold; color: ${color};">${icono} ${kpis.delta_tmms > 0 ? '+' : ''}${kpis.delta_tmms}</div>
                <div style="font-size: 11px; color: #999;">${kpis.tmms_inicial} → ${kpis.tmms_final} (${kpis.porcentaje_mejora_tmms > 0 ? '+' : ''}${kpis.porcentaje_mejora_tmms}%)</div>
            </div>
        `);
    }

    // Reducción de Riesgo (Opción 2: íconos y colores)
    let iconoRiesgo, colorRiesgo, textoEstado;

    if (kpis.delta_riesgo < 0) {
        // Mejoró (bajó el riesgo) - VERDE
        iconoRiesgo = '📉';
        colorRiesgo = '#27ae60';
        textoEstado = 'Mejorando';
    } else if (kpis.delta_riesgo > 0) {
        // Empeoró (subió el riesgo) - ROJO
        iconoRiesgo = '📈';
        colorRiesgo = '#e74c3c';
        textoEstado = 'Empeorando';
    } else {
        // Sin cambios - GRIS
        iconoRiesgo = '➖';
        colorRiesgo = '#95a5a6';
        textoEstado = 'Sin cambio';
    }

    tarjetas.push(`
        <div style="background: white; padding: 15px; border-radius: 8px; border-left: 4px solid ${colorRiesgo}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="font-size: 12px; color: #666; margin-bottom: 8px;">Reducción de Riesgo</div>
            <div style="font-size: 15px; color: ${colorRiesgo}; font-weight: 600; margin-bottom: 5px;">
                ${iconoRiesgo} Reducción: ${Math.abs(kpis.delta_riesgo).toFixed(1)} puntos (${textoEstado})
            </div>
            <div style="font-size: 13px; color: #555;">
                Riesgo: ${kpis.riesgo_inicial}% → ${kpis.riesgo_final}%
            </div>
        </div>
    `);

    // Progreso del Programa (antes: Adherencia)
    const colorAdherencia = kpis.adherencia_porcentaje === 100 ? '#27ae60' : (kpis.adherencia_porcentaje >= 75 ? '#f39c12' : '#e74c3c');

    // Generar barra de progreso visual
    const totalBarras = 10;
    const barrasLlenas = Math.round((kpis.adherencia_porcentaje / 100) * totalBarras);
    const barrasVacias = totalBarras - barrasLlenas;
    const barraVisual = '█'.repeat(barrasLlenas) + '░'.repeat(barrasVacias);

    tarjetas.push(`
        <div style="background: white; padding: 15px; border-radius: 8px; border-left: 4px solid ${colorAdherencia}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="font-size: 12px; color: #666; margin-bottom: 8px;">Progreso del Programa</div>
            <div style="font-size: 13px; color: #555; margin-bottom: 3px;">
                ${kpis.adherencia}/8 sesiones (${kpis.adherencia_porcentaje}%)
            </div>
            <div style="font-size: 16px; color: ${colorAdherencia}; font-family: monospace; letter-spacing: 2px; margin-top: 5px;">
                ${barraVisual}
            </div>
        </div>
    `);

    // Duración Programa
    tarjetas.push(`
        <div style="background: white; padding: 15px; border-radius: 8px; border-left: 4px solid #3498db; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="font-size: 12px; color: #666; margin-bottom: 5px;">⏱️ Duración</div>
            <div style="font-size: 24px; font-weight: bold; color: #3498db;">${kpis.dias_programa}</div>
            <div style="font-size: 11px; color: #999;">días en programa</div>
        </div>
    `);

    return tarjetas.join('');
}

// Variables globales para los gráficos
let evolucionChartInstance = null;
let radarPreChartInstance = null;
let radarPostChartInstance = null;

// Función para crear gráfico de evolución del riesgo
function crearGraficoEvolucion(evolucion, nombreUsuario) {
    const canvas = document.getElementById('evolucionChart');
    if (!canvas) return;

    if (evolucionChartInstance) {
        evolucionChartInstance.destroy();
    }

    const ctx = canvas.getContext('2d');

    // Extraer datos
    const sesiones = evolucion.map(e => `S${e.sesion}`);
    const probabilidades = evolucion.map(e => e.probabilidad);

    // Plugin personalizado para zonas de riesgo de fondo
    const zonasRiesgoPlugin = {
        id: 'zonasRiesgo',
        beforeDraw: (chart) => {
            const {ctx, chartArea: {left, right, top, bottom, width, height}, scales: {y}} = chart;

            // Zona VERDE (0-30%): Riesgo Bajo
            ctx.fillStyle = 'rgba(46, 204, 113, 0.15)';
            const yTop30 = y.getPixelForValue(30);
            const yBottom0 = y.getPixelForValue(0);
            ctx.fillRect(left, yTop30, width, yBottom0 - yTop30);

            // Zona AMARILLA (30-60%): Riesgo Moderado
            ctx.fillStyle = 'rgba(241, 196, 15, 0.15)';
            const yTop60 = y.getPixelForValue(60);
            const yBottom30 = y.getPixelForValue(30);
            ctx.fillRect(left, yTop60, width, yBottom30 - yTop60);

            // Zona ROJA (60-100%): Riesgo Alto
            ctx.fillStyle = 'rgba(231, 76, 60, 0.15)';
            const yTop100 = y.getPixelForValue(100);
            const yBottom60 = y.getPixelForValue(60);
            ctx.fillRect(left, yTop100, width, yBottom60 - yTop100);

            // Etiquetas de zona (opcional - en el margen derecho)
            ctx.font = 'bold 11px Arial';
            ctx.textAlign = 'left';

            ctx.fillStyle = 'rgba(46, 204, 113, 0.8)';
            ctx.fillText('BAJO', right + 5, (yTop30 + yBottom0) / 2);

            ctx.fillStyle = 'rgba(241, 196, 15, 0.9)';
            ctx.fillText('MODERADO', right + 5, (yTop60 + yBottom30) / 2);

            ctx.fillStyle = 'rgba(231, 76, 60, 0.9)';
            ctx.fillText('ALTO', right + 5, (yTop100 + yBottom60) / 2);
        }
    };

    // Plugin personalizado para etiquetas en los puntos
    const etiquetasPuntosPlugin = {
        id: 'etiquetasPuntos',
        afterDatasetsDraw: (chart) => {
            const {ctx, chartArea, scales: {x, y}} = chart;
            const dataset = chart.data.datasets[0];
            const meta = chart.getDatasetMeta(0);

            ctx.save();
            ctx.font = 'bold 13px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'bottom';
            ctx.fillStyle = '#2c3e50';

            meta.data.forEach((point, index) => {
                const value = dataset.data[index];
                const label = value.toFixed(1) + '%';

                // Dibujar el valor arriba del punto
                ctx.fillText(label, point.x, point.y - 12);
            });

            ctx.restore();
        }
    };

    evolucionChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: sesiones,
            datasets: [{
                label: 'Probabilidad de Crisis (%)',
                data: probabilidades,
                borderColor: 'rgb(231, 76, 60)',
                backgroundColor: 'rgba(231, 76, 60, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.3,
                pointRadius: 8,
                pointHoverRadius: 10,
                pointBackgroundColor: 'rgb(231, 76, 60)',
                pointBorderColor: '#fff',
                pointBorderWidth: 3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            layout: {
                padding: {
                    right: 70  // Espacio para las etiquetas de zona
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    },
                    title: {
                        display: true,
                        text: 'Nivel de Riesgo Emocional',
                        font: {
                            size: 13,
                            weight: 'bold'
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Sesión',
                        font: {
                            size: 13,
                            weight: 'bold'
                        }
                    },
                    grid: {
                        display: false
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        font: {
                            size: 12
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const value = context.parsed.y;
                            let nivel = '';
                            if (value < 30) nivel = 'Riesgo Bajo';
                            else if (value < 60) nivel = 'Riesgo Moderado';
                            else nivel = 'Riesgo Alto';
                            return `${nivel}: ${value.toFixed(1)}%`;
                        }
                    }
                }
            }
        },
        plugins: [zonasRiesgoPlugin, etiquetasPuntosPlugin]
    });
}

// Función para crear gráficos comparativos TMMS Pre-Post
function crearGraficosComparacionTMMS(tmms, nombreUsuario) {
    const canvasPre = document.getElementById('radarPreChart');
    const canvasPost = document.getElementById('radarPostChart');

    if (!canvasPre || !canvasPost) return;

    // Destruir gráficos anteriores
    if (radarPreChartInstance) radarPreChartInstance.destroy();
    if (radarPostChartInstance) radarPostChartInstance.destroy();

    const labels = ['Atención', 'Claridad', 'Reparación'];

    // Datos iniciales
    const datosIniciales = tmms.inicial ? [
        tmms.inicial.atencion || 0,
        tmms.inicial.claridad || 0,
        tmms.inicial.reparacion || 0
    ] : [0, 0, 0];

    // Datos finales (si existen, sino usar ceros)
    const datosFinales = tmms.final ? [
        tmms.final.atencion || 0,
        tmms.final.claridad || 0,
        tmms.final.reparacion || 0
    ] : [0, 0, 0];

    // Configuración común
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: true,
        scales: {
            r: {
                beginAtZero: true,
                max: 40,
                min: 0,
                ticks: {
                    stepSize: 10
                },
                pointLabels: {
                    font: {
                        size: 12,
                        weight: 'bold'
                    }
                }
            }
        },
        plugins: {
            legend: {
                display: false
            }
        }
    };

    // Gráfico PRE (rojo)
    const ctxPre = canvasPre.getContext('2d');
    radarPreChartInstance = new Chart(ctxPre, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Inicial',
                data: datosIniciales,
                backgroundColor: 'rgba(231, 76, 60, 0.2)',
                borderColor: 'rgb(231, 76, 60)',
                borderWidth: 2,
                pointBackgroundColor: 'rgb(231, 76, 60)',
                pointBorderColor: '#fff',
                pointRadius: 5
            }]
        },
        options: commonOptions
    });

    // Gráfico POST (verde)
    const ctxPost = canvasPost.getContext('2d');
    radarPostChartInstance = new Chart(ctxPost, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Final',
                data: datosFinales,
                backgroundColor: 'rgba(39, 174, 96, 0.2)',
                borderColor: 'rgb(39, 174, 96)',
                borderWidth: 2,
                pointBackgroundColor: 'rgb(39, 174, 96)',
                pointBorderColor: '#fff',
                pointRadius: 5
            }]
        },
        options: commonOptions
    });
}

// Marcar usuario como revisado
async function marcarRevisado(userId) {
    try {
        const response = await fetch(`/admin/api/usuario/${userId}/marcar-revisado`, {
            method: 'POST',
            credentials: 'include'
        });

        const result = await response.json();

        if (result.status === 'success') {
            alert('Usuario marcado como revisado');
            cerrarModal();
            cargarUsuarios();
        }
    } catch (error) {
        console.error('Error marcando como revisado:', error);
        alert('Error al marcar como revisado');
    }
}

// Cerrar modal
function cerrarModal() {
    document.getElementById('modal-detalles').style.display = 'none';
}

// Cerrar modal al hacer clic fuera
window.onclick = function(event) {
    const modal = document.getElementById('modal-detalles');
    if (event.target == modal) {
        cerrarModal();
    }
}

// Cerrar sesión
async function cerrarSesion() {
    if (confirm('¿Estás seguro que quieres cerrar sesión?')) {
        try {
            await fetch('/admin/api/logout', {
                method: 'POST',
                credentials: 'include'
            });
            window.location.href = '/';
        } catch (error) {
            console.error('Error cerrando sesión:', error);
            window.location.href = '/';
        }
    }
}
