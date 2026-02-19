# Sistema de Gestión de Turnos - Centro de Diagnóstico por Imágenes

Sistema profesional de gestión de colas y turnos orientado a centros de diagnóstico médico por imágenes.

## Características Principales

### 🎫 Kiosko de Auto-Atención
- Interfaz táctil para generación de turnos
- Servicios específicos: Resonancia, Tomografía, Ecografía, Rayos X, Mamografía
- Impresión automática de tickets con código QR
- Categorización de prioridades (embarazadas, adultos mayores, discapacitados)

### 📺 Monitor de Sala de Espera
- Pantalla de alta visibilidad con llamados en tiempo real
- Notificaciones por voz automáticas
- Historial de últimos llamados
- Barra de noticias con información relevante
- Reloj y fecha en tiempo real

### 👨‍⚕️ Panel de Control Profesional
- Gestión multi-puesto (Salas de Resonancia, Tomografía, Ecografía, etc.)
- Estadísticas en tiempo real:
  - Total de pacientes del día
  - Pacientes en espera
  - Pacientes atendidos
  - Tiempo promedio de espera
- Llamado de próximo paciente con asignación automática
- Repetición de llamados

### 📱 Seguimiento Móvil
- Código QR en cada ticket impreso
- Vista web responsive para pacientes
- Información en tiempo real:
  - Posición en la fila
  - Personas delante
  - Notificación cuando es su turno
  - Sala asignada

### ⚙️ Panel de Administración
- Gestión completa de servicios/estudios disponibles
- Interfaz visual intuitiva
- Operaciones CRUD:
  - **Agregar** nuevos estudios con nombre e ícono personalizado
  - **Editar** nombre de servicios existentes
  - **Activar/Desactivar** servicios sin eliminarlos
  - **Eliminar** servicios que ya no se ofrecen
- Selector de emojis médicos para iconos
- Kiosko dinámico que se actualiza automáticamente
- Control de orden de aparición en el kiosko

## Tecnologías Utilizadas

- **Backend**: Python Flask + SQLAlchemy
- **Base de Datos**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Diseño**: Glassmorphism, Dark Mode, Animaciones CSS
- **APIs**: Web Speech API (notificaciones por voz)

## Instalación y Uso

1. Instalar dependencias:
```bash
pip install flask flask-sqlalchemy
```

2. Iniciar el servidor:
```bash
python server.py
```

3. Acceder a las interfaces:
- **Menú Principal**: http://localhost:5001/
- **Kiosko**: http://localhost:5001/kiosk.html
- **Monitor de Sala**: http://localhost:5001/panel.html
- **Panel de Control**: http://localhost:5001/atencion.html
- **Administración**: http://localhost:5001/admin.html
- **Seguimiento Móvil**: http://localhost:5001/mobile.html?id=X

## Configuración de Puestos

El sistema soporta múltiples puestos de atención:
- **RX**: Sala de Rayos X
- **RM**: Sala de Resonancia Magnética
- **TC**: Sala de Tomografía Computada
- **ECO**: Sala de Ecografía
- **REC-1/REC-2**: Recepciones
- **ENTREGA**: Entrega de estudios

## Características Avanzadas

- ✅ Persistencia de datos en base de datos SQLite
- ✅ Sincronización en tiempo real entre todas las pantallas
- ✅ Impresión automática de tickets
- ✅ Códigos QR para seguimiento móvil
- ✅ Notificaciones por voz personalizadas por sala
- ✅ Estadísticas y métricas en tiempo real
- ✅ Diseño responsive y profesional
- ✅ Sistema de prioridades automático

## Licencia

Sistema desarrollado para uso profesional en centros médicos.
