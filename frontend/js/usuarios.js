// Gestión de Usuarios ANNIE - CRUD Completo
let usuariosData = [];

// Cargar usuarios al iniciar
document.addEventListener('DOMContentLoaded', function() {
    cargarUsuarios();
});

// CARGAR USUARIOS (READ)
async function cargarUsuarios() {
    try {
        const response = await fetch('/admin/api/usuarios/gestion', {
            credentials: 'include'
        });

        if (response.status === 401) {
            window.location.href = '/';
            return;
        }

        const result = await response.json();

        if (result.status === 'success') {
            usuariosData = result.data;
            mostrarUsuarios(usuariosData);
        } else {
            mostrarError('Error al cargar usuarios');
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error de conexión');
    }
}

// MOSTRAR USUARIOS EN TABLA
function mostrarUsuarios(usuarios) {
    const tbody = document.getElementById('usuarios-tbody');

    if (usuarios.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="loading">No hay usuarios</td></tr>';
        return;
    }

    tbody.innerHTML = usuarios.map(user => {
        const fechaRegistro = new Date(user.fecha_registro).toLocaleDateString('es-ES');
        const testInicial = user.test_inicial_completado ?
            `<span class="badge badge-success">✓ Completado</span>` :
            `<span class="badge badge-warning">Pendiente</span>`;
        const testFinal = user.test_final_completado ?
            `<span class="badge badge-success">✓ Completado</span>` :
            `<span class="badge badge-danger">No</span>`;

        return `
            <tr>
                <td>${user.id}</td>
                <td><strong>${user.nombre}</strong></td>
                <td>${user.email}</td>
                <td>${fechaRegistro}</td>
                <td>${testInicial}</td>
                <td>${user.sesiones_completadas}/8</td>
                <td>Semana ${user.semana_actual}</td>
                <td>${testFinal}</td>
                <td>
                    <div class="btn-actions">
                        <button class="btn-edit" onclick="abrirModalEditar(${user.id})">✏️ Editar</button>
                        <button class="btn-delete" onclick="confirmarEliminar(${user.id}, '${user.nombre}')">🗑️ Eliminar</button>
                    </div>
                </td>
            </tr>
        `;
    }).join('');
}

// BÚSQUEDA
function buscarUsuarios() {
    const search = document.getElementById('search-input').value.toLowerCase();
    const filtrados = usuariosData.filter(user =>
        user.nombre.toLowerCase().includes(search) ||
        user.email.toLowerCase().includes(search)
    );
    mostrarUsuarios(filtrados);
}

// FILTROS
function filtrarUsuarios() {
    const filtro = document.getElementById('filter-status').value;
    let filtrados = usuariosData;

    if (filtro === 'activos') {
        filtrados = usuariosData.filter(user => user.test_inicial_completado === 1);
    } else if (filtro === 'sin-test') {
        filtrados = usuariosData.filter(user => user.test_inicial_completado === 0);
    } else if (filtro === 'completados') {
        filtrados = usuariosData.filter(user => user.test_final_completado === 1);
    }

    mostrarUsuarios(filtrados);
}

// MODAL CREAR - Mostrar
function mostrarModalCrear() {
    document.getElementById('modal-crear').style.display = 'block';
    document.getElementById('form-crear').reset();
    document.getElementById('puntajes-iniciales').style.display = 'none';
}

function cerrarModalCrear() {
    document.getElementById('modal-crear').style.display = 'none';
}

function toggleTestInicial() {
    const checked = document.getElementById('crear-test-inicial').checked;
    document.getElementById('puntajes-iniciales').style.display = checked ? 'block' : 'none';
}

// CREAR USUARIO (CREATE)
async function crearUsuario(event) {
    event.preventDefault();

    const testInicial = document.getElementById('crear-test-inicial').checked;

    const datos = {
        nombre: document.getElementById('crear-nombre').value,
        email: document.getElementById('crear-email').value,
        password: document.getElementById('crear-password').value,
        test_inicial_completado: testInicial ? 1 : 0,
        semana_actual: parseInt(document.getElementById('crear-semana').value),
        sesiones_completadas: parseInt(document.getElementById('crear-sesiones').value)
    };

    if (testInicial) {
        datos.puntaje_atencion_inicial = parseInt(document.getElementById('crear-atencion').value) || null;
        datos.puntaje_claridad_inicial = parseInt(document.getElementById('crear-claridad').value) || null;
        datos.puntaje_reparacion_inicial = parseInt(document.getElementById('crear-reparacion').value) || null;
    }

    try {
        const response = await fetch('/admin/api/usuarios/crear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(datos)
        });

        const result = await response.json();

        if (result.status === 'success') {
            alert('✅ Usuario creado exitosamente');
            cerrarModalCrear();
            cargarUsuarios();
        } else {
            alert('❌ Error: ' + (result.message || 'No se pudo crear el usuario'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Error de conexión');
    }
}

// MODAL EDITAR - Abrir
async function abrirModalEditar(userId) {
    try {
        const response = await fetch(`/admin/api/usuarios/${userId}/detalle`, {
            credentials: 'include'
        });

        const result = await response.json();

        if (result.status === 'success') {
            const user = result.data;

            document.getElementById('editar-id').value = user.id;
            document.getElementById('editar-nombre').value = user.nombre;
            document.getElementById('editar-email').value = user.email;
            document.getElementById('editar-password').value = '';

            document.getElementById('editar-test-inicial').checked = user.test_inicial_completado === 1;
            document.getElementById('editar-atencion').value = user.puntaje_atencion_inicial || '';
            document.getElementById('editar-claridad').value = user.puntaje_claridad_inicial || '';
            document.getElementById('editar-reparacion').value = user.puntaje_reparacion_inicial || '';

            document.getElementById('editar-semana').value = user.semana_actual;
            document.getElementById('editar-sesiones').value = user.sesiones_completadas;
            document.getElementById('editar-test-final').checked = user.test_final_completado === 1;

            toggleTestInicialEditar();
            document.getElementById('modal-editar').style.display = 'block';
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Error al cargar datos del usuario');
    }
}

function cerrarModalEditar() {
    document.getElementById('modal-editar').style.display = 'none';
}

function toggleTestInicialEditar() {
    const checked = document.getElementById('editar-test-inicial').checked;
    document.getElementById('puntajes-iniciales-editar').style.display = checked ? 'block' : 'none';
}

// EDITAR USUARIO (UPDATE)
async function editarUsuario(event) {
    event.preventDefault();

    const userId = document.getElementById('editar-id').value;
    const testInicial = document.getElementById('editar-test-inicial').checked;
    const testInicialAnterior = usuariosData.find(u => u.id == userId)?.test_inicial_completado;
    const password = document.getElementById('editar-password').value;

    const datos = {
        nombre: document.getElementById('editar-nombre').value,
        email: document.getElementById('editar-email').value,
        test_inicial_completado: testInicial ? 1 : 0,
        semana_actual: parseInt(document.getElementById('editar-semana').value),
        sesiones_completadas: parseInt(document.getElementById('editar-sesiones').value),
        test_final_completado: document.getElementById('editar-test-final').checked ? 1 : 0
    };

    // Solo incluir password si se escribió algo
    if (password) {
        datos.password = password;
    }

    if (testInicial) {
        datos.puntaje_atencion_inicial = parseInt(document.getElementById('editar-atencion').value) || null;
        datos.puntaje_claridad_inicial = parseInt(document.getElementById('editar-claridad').value) || null;
        datos.puntaje_reparacion_inicial = parseInt(document.getElementById('editar-reparacion').value) || null;
    } else {
        // Si se está borrando el test, establecer puntajes en null explícitamente
        datos.puntaje_atencion_inicial = null;
        datos.puntaje_claridad_inicial = null;
        datos.puntaje_reparacion_inicial = null;
    }

    try {
        const response = await fetch(`/admin/api/usuarios/${userId}/editar`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(datos)
        });

        const result = await response.json();

        if (result.status === 'success') {
            // Mensaje específico si se borró el test
            if (testInicialAnterior && !testInicial) {
                alert('✅ Usuario actualizado exitosamente\n\n🗑️ Datos del test inicial ELIMINADOS:\n- Puntajes de Atención, Claridad y Reparación borrados\n- Estado marcado como "Test Pendiente"');
            } else if (!testInicialAnterior && testInicial) {
                alert('✅ Usuario actualizado exitosamente\n\n✨ Test inicial AGREGADO con los puntajes ingresados');
            } else {
                alert('✅ Usuario actualizado exitosamente');
            }
            cerrarModalEditar();
            cargarUsuarios();
        } else {
            alert('❌ Error: ' + (result.message || 'No se pudo actualizar el usuario'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Error de conexión');
    }
}

// ELIMINAR USUARIO (DELETE)
function confirmarEliminar(userId, nombre) {
    if (confirm(`¿Estás seguro de eliminar al usuario "${nombre}"?\n\n⚠️ Esta acción NO se puede deshacer y eliminará:\n- Todos sus mensajes\n- Todas sus evaluaciones\n- Todo su progreso`)) {
        eliminarUsuario(userId);
    }
}

async function eliminarUsuario(userId) {
    try {
        const response = await fetch(`/admin/api/usuarios/${userId}/eliminar`, {
            method: 'DELETE',
            credentials: 'include'
        });

        const result = await response.json();

        if (result.status === 'success') {
            alert('✅ Usuario eliminado exitosamente');
            cargarUsuarios();
        } else {
            alert('❌ Error: ' + (result.message || 'No se pudo eliminar el usuario'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Error de conexión');
    }
}

// UTILIDADES
function mostrarError(mensaje) {
    const tbody = document.getElementById('usuarios-tbody');
    tbody.innerHTML = `<tr><td colspan="9" class="loading" style="color: #e74c3c;">${mensaje}</td></tr>`;
}

// Cerrar modales al hacer clic fuera
window.onclick = function(event) {
    const modalCrear = document.getElementById('modal-crear');
    const modalEditar = document.getElementById('modal-editar');

    if (event.target == modalCrear) {
        cerrarModalCrear();
    }
    if (event.target == modalEditar) {
        cerrarModalEditar();
    }
}
