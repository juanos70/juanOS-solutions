# 📋 Sistema de Gestión de Pacientes y Turnos Programados

## ✨ Nueva Funcionalidad Implementada

El sistema ahora incluye **gestión inteligente de pacientes y turnos programados**. Esto permite:

### 🎯 Características Principales:

1. **Registro de Pacientes**
   - Almacena DNI, nombre, apellido, teléfono y email
   - Búsqueda rápida por DNI
   - Evita duplicados automáticamente

2. **Turnos Programados**
   - Agendar turnos con fecha y hora específica
   - Asignar especialidad (Cirugía, Control, Consulta, etc.)
   - Agregar notas adicionales

3. **Reconocimiento Automático en Kiosco**
   - Cuando un paciente con turno ingresa su DNI
   - El sistema lo saluda por nombre
   - Muestra su turno programado
   - Genera el ticket automáticamente

---

## 🚀 Cómo Usar el Sistema

### Paso 1: Actualizar la Base de Datos

**IMPORTANTE:** Ejecuta esto UNA SOLA VEZ antes de usar el nuevo sistema:

```
ACTUALIZAR_BD.bat
```

Esto creará las nuevas tablas de pacientes y turnos en la base de datos.

---

### Paso 2: Gestión de Pacientes (Recepción)

1. **Abrir el Panel de Gestión:**
   - Inicia el servidor: `app_servidor.bat`
   - Abre en el navegador: `http://localhost:5001/gestion_pacientes.html`

2. **Registrar un Nuevo Paciente:**
   - Ingresa el DNI del paciente
   - Click en "🔍 Buscar Paciente"
   - Si no existe, completa el formulario con:
     - Nombre
     - Apellido
     - Teléfono (opcional)
     - Email (opcional)
   - Click en "✅ Registrar Paciente"

3. **Agendar un Turno:**
   - Después de buscar/registrar al paciente
   - Completa los datos del turno:
     - **Fecha:** Día del turno
     - **Hora:** Hora exacta (ej: 09:30, 14:00)
     - **Servicio:** Selecciona el servicio
     - **Especialidad:** Cirugía, Control, Consulta, etc.
     - **Notas:** Observaciones adicionales (opcional)
   - Click en "📅 Agendar Turno"

---

### Paso 3: Experiencia del Paciente en el Kiosco

#### Escenario A: Paciente CON turno programado para HOY

1. El paciente ingresa su DNI
2. El sistema lo reconoce automáticamente
3. Muestra mensaje personalizado:
   ```
   ¡Bienvenido/a JUAN PÉREZ!
   
   Su turno programado es:
   CIRUGÍA
   Hora: 09:30
   ```
4. Genera el ticket automáticamente después de 3 segundos
5. Imprime el comprobante

#### Escenario B: Paciente SIN turno o turno en otra fecha

1. El paciente ingresa su DNI
2. Continúa el flujo normal:
   - Selecciona "Con turno" o "Sin turno"
   - Elige el servicio
   - Genera el ticket

---

## 📊 Ejemplos de Uso

### Ejemplo 1: Paciente con Cirugía Programada

**En Recepción:**
- DNI: 12345678
- Nombre: María
- Apellido: González
- Fecha: 2026-02-04
- Hora: 10:00
- Especialidad: Cirugía

**En el Kiosco (el día 2026-02-04):**
- María ingresa su DNI: 12345678
- Ve: "¡Bienvenido/a María González! Su turno programado es: CIRUGÍA - Hora: 10:00"
- Recibe su ticket automáticamente

### Ejemplo 2: Paciente para Control

**En Recepción:**
- DNI: 87654321
- Nombre: Carlos
- Apellido: Rodríguez
- Fecha: 2026-02-05
- Hora: 15:30
- Especialidad: Control

**En el Kiosco (el día 2026-02-05):**
- Carlos ingresa su DNI: 87654321
- Ve: "¡Bienvenido/a Carlos Rodríguez! Su turno programado es: CONTROL - Hora: 15:30"
- Recibe su ticket automáticamente

---

## 🔧 API Endpoints Disponibles

Para desarrolladores que quieran integrar con otros sistemas:

### Buscar Paciente por DNI
```
GET /api/patients/search/{dni}
```

### Registrar Nuevo Paciente
```
POST /api/patients
Body: {
  "dni": "12345678",
  "first_name": "Juan",
  "last_name": "Pérez",
  "phone": "1234567890",
  "email": "juan@example.com"
}
```

### Crear Turno Programado
```
POST /api/appointments
Body: {
  "dni": "12345678",
  "service_id": 1,
  "date": "2026-02-04",
  "time": "10:00",
  "specialty": "Cirugía",
  "notes": "Operación de cataratas"
}
```

### Buscar Turno del Día por DNI
```
GET /api/appointments/today/{dni}
```

---

## ⚠️ Notas Importantes

1. **Horarios:** Los turnos se pueden agendar para cualquier fecha futura
2. **Especialidades:** Puedes personalizar las especialidades en `gestion_pacientes.html`
3. **Servicios:** Los servicios se cargan automáticamente desde la configuración del sistema
4. **DNI Único:** Cada paciente solo puede registrarse una vez con el mismo DNI
5. **Turnos Múltiples:** Un paciente puede tener varios turnos programados en diferentes fechas

---

## 🎨 Personalización

### Agregar más Especialidades

Edita `gestion_pacientes.html`, busca el select de especialidad y agrega opciones:

```html
<select id="specialty">
    <option value="Consulta General">Consulta General</option>
    <option value="Control">Control</option>
    <option value="Cirugía">Cirugía</option>
    <option value="Tu Nueva Especialidad">Tu Nueva Especialidad</option>
</select>
```

---

## 📞 Soporte

Si tienes dudas o problemas:
1. Verifica que el servidor esté corriendo (`app_servidor.bat`)
2. Revisa que ejecutaste `ACTUALIZAR_BD.bat`
3. Verifica la consola del navegador (F12) para errores

---

**¡El sistema está listo para usar! 🎉**
