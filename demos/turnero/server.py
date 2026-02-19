from flask import Flask, render_template, request, jsonify, send_from_directory, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
import socket
import sys
import hashlib
import subprocess
import json
from datetime import datetime, date, timedelta

# Get absolute path for database
if os.environ.get('ANDROID_DATA'):
    # Caso Android (Chaquopy): Usar carpeta de archivos privados de la app
    # En Android, el directorio actual ya está en la carpeta correcta
    BASE_DIR = os.getcwd()
    print(f"[ANDROID] Directorio de trabajo: {BASE_DIR}")
    
    # Intentar obtener el directorio de archivos de la app
    try:
        # Chaquopy automáticamente configura el directorio de trabajo
        # en la carpeta de archivos privados de la app
        if not os.access(BASE_DIR, os.W_OK):
            # Si no tenemos permisos de escritura, usar /data/data/<package>/files
            BASE_DIR = '/data/data/com.spina.turnero.servidor/files'
            print(f"[ANDROID] Usando directorio alternativo: {BASE_DIR}")
    except Exception as e:
        print(f"[ANDROID] Advertencia al verificar permisos: {e}")
else:
    if getattr(sys, 'frozen', False):
        BASE_DIR = os.path.dirname(sys.executable)
    else:
        BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DB_PATH = os.path.join(BASE_DIR, 'turnero.db')
print(f"Ruta de base de datos: {DB_PATH}")

app = Flask(__name__, static_folder='.', static_url_path='', template_folder='.')
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'super_secret_key_change_in_production'

db = SQLAlchemy(app)

# Fuerza CORS manual por si la extensión falla en Android
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# ================= MODELS =================

# Association Table for Counter <-> Services
counter_services = db.Table('counter_services',
    db.Column('counter_id', db.Integer, db.ForeignKey('counter.id'), primary_key=True),
    db.Column('service_id', db.Integer, db.ForeignKey('service.id'), primary_key=True)
)

class Config(db.Model):
    key = db.Column(db.String(50), primary_key=True)
    value = db.Column(db.String(500))

class Unit(db.Model): # Sucursal / Unidad
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True)
    
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'code': self.code}

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False) # admin, reception, attendant
    name = db.Column(db.String(100))
    unit_id = db.Column(db.Integer, db.ForeignKey('unit.id'), nullable=True)
    
    def to_dict(self):
        return {'id': self.id, 'username': self.username, 'role': self.role, 'name': self.name, 'unit_id': self.unit_id}

class Priority(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    weight = db.Column(db.Integer, default=1) # 1=Normal, 2=Prioritario
    color = db.Column(db.String(20), default='#ffffff')
    
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'weight': self.weight, 'color': self.color}

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    prefix = db.Column(db.String(5), default='A') # Letra del turno (A, B, C)
    icon = db.Column(db.String(10), default='📋')
    active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'prefix': self.prefix, 'icon': self.icon, 'active': self.active}

class Counter(db.Model): # Guichê / Puesto
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50)) # Caja 1, Box 2
    type = db.Column(db.String(20), default='consultation') # 'reception' o 'consultation'
    unit_id = db.Column(db.Integer, db.ForeignKey('unit.id'))
    services = db.relationship('Service', secondary=counter_services, lazy='subquery')
    
    def to_dict(self):
        unit = Unit.query.get(self.unit_id)
        return {
            'id': self.id, 
            'name': self.name, 
            'type': self.type,
            'unit_id': self.unit_id,
            'unit_name': unit.name if unit else 'Atención Central',
            'services': [s.name for s in self.services]
        }

class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    unit_id = db.Column(db.Integer, db.ForeignKey('unit.id'))
    code = db.Column(db.String(20), nullable=False) # A001, P001
    
    priority_id = db.Column(db.Integer, db.ForeignKey('priority.id'))
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'))
    
    status = db.Column(db.String(20), default='waiting') # waiting, calling, serving, completed
    counter_id = db.Column(db.Integer, db.ForeignKey('counter.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    called_at = db.Column(db.DateTime, nullable=True)
    attention_start = db.Column(db.DateTime, nullable=True)
    attention_end = db.Column(db.DateTime, nullable=True)
    metadata_json = db.Column(db.Text, nullable=True) # Almacena DNI, tipo, etc.

    priority = db.relationship('Priority')
    service = db.relationship('Service')
    counter = db.relationship('Counter')

    def to_dict(self):
        import json
        meta = {}
        if self.metadata_json:
            try: meta = json.loads(self.metadata_json)
            except: pass
        
        # Inyectar nombre si hay DNI y no está en meta
        if 'dni' in meta and not meta.get('full_name'):
            patient = Patient.query.filter_by(dni=str(meta['dni'])).first()
            if patient:
                meta['full_name'] = f"{patient.first_name} {patient.last_name}"

        return {
            'id': self.id,
            'code': self.code,
            'priority': self.priority.name if self.priority else 'Normal',
            'priority_color': self.priority.color if self.priority else '#fff',
            'service': self.service.name if self.service else 'General',
            'status': self.status,
            'counter': self.counter.name if self.counter else None,
            'counter_id': self.counter_id,
            'timestamp': self.created_at.isoformat(),
            'called_at': self.called_at.isoformat() if self.called_at else None,
            'meta': meta
        }

class Patient(db.Model):
    """Pacientes registrados en el sistema"""
    id = db.Column(db.Integer, primary_key=True)
    dni = db.Column(db.String(20), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'dni': self.dni,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': f"{self.first_name} {self.last_name}",
            'phone': self.phone,
            'email': self.email
        }


class Appointment(db.Model):
    """Turnos programados"""
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.String(10), nullable=False)  # "09:30", "14:00"
    specialty = db.Column(db.String(100), nullable=True)  # "Cirugía", "Control", "Consulta"
    notes = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='scheduled')  # scheduled, confirmed, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    patient = db.relationship('Patient', backref='appointments')
    service = db.relationship('Service')
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient': self.patient.to_dict() if self.patient else None,
            'service': self.service.name if self.service else None,
            'service_id': self.service_id,
            'date': self.appointment_date.isoformat(),
            'time': self.appointment_time,
            'specialty': self.specialty,
            'notes': self.notes,
            'status': self.status
        }


# ================= INIT =================

# Caching global para evitar overhead de subprocess/DB en cada request
_CACHED_HWID = None
_CACHED_LICENSE_STATUS = None
_LAST_LICENSE_CHECK = None

def get_hwid():
    """Genera un ID único para esta PC basado en el hardware con caché"""
    global _CACHED_HWID
    if _CACHED_HWID: return _CACHED_HWID
        
    try:
        # En Android no existen comandos wmic de Windows
        if sys.platform == 'android' or os.name != 'nt':
            import uuid
            _CACHED_HWID = hashlib.sha256(str(uuid.getnode()).encode()).hexdigest()[:16].upper()
            return _CACHED_HWID

        # Intentamos obtener el SERIAL de la placa base (PowerShell - Método Moderno)
        try:
            cmd = 'powershell -command "Get-CimInstance -ClassName Win32_BaseBoard | Select-Object -ExpandProperty SerialNumber"'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            serial = result.stdout.strip()
        except: serial = ""
        
        if not serial or serial.lower() == "none" or "error" in serial.lower():
            # Si falla, usamos el UUID del producto
            try:
                cmd = 'powershell -command "Get-CimInstance -ClassName Win32_ComputerSystemProduct | Select-Object -ExpandProperty UUID"'
                result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                serial = result.stdout.strip()
            except: serial = ""

        # Fallback final: UUID aleatorio (Si PowerShell falla, NO usar wmic que tira error en consola)
        if not serial:
            import uuid
            serial = str(uuid.getnode())
            
        _CACHED_HWID = hashlib.sha256(serial.encode()).hexdigest()[:16].upper()
        return _CACHED_HWID
    except:
        return "UNKNOWN-HWID"

def check_license():
    """Verifica si la licencia es válida con caché (30 segundos)"""
    global _CACHED_LICENSE_STATUS, _LAST_LICENSE_CHECK
    
    now = datetime.now()
    if _LAST_LICENSE_CHECK and (now - _LAST_LICENSE_CHECK).total_seconds() < 30:
        return _CACHED_LICENSE_STATUS

    hwid = get_hwid()
    
    try:
        # 1. Verificar si hay una Master Key válida
        license_key = Config.query.get('license_key')
        if license_key and license_key.value:
            expected_key = hashlib.sha256((hwid + "SPINA_SECRET_2026").encode()).hexdigest()[:24].upper()
            if license_key.value == expected_key:
                _CACHED_LICENSE_STATUS = (True, "Licencia Activa")
                _LAST_LICENSE_CHECK = now
                return _CACHED_LICENSE_STATUS

        # 2. Verificar periodo de prueba
        trial_start = Config.query.get('trial_start_date')
        if not trial_start or not trial_start.value:
            if not trial_start:
                trial_start = Config(key='trial_start_date', value=datetime.now().strftime('%Y-%m-%d'))
                db.session.add(trial_start)
            else:
                trial_start.value = datetime.now().strftime('%Y-%m-%d')
            db.session.commit()
        
        start_date = datetime.strptime(trial_start.value, '%Y-%m-%d')
        days_passed = (datetime.now() - start_date).days
        
        if days_passed <= 15:
            _CACHED_LICENSE_STATUS = (True, f"Modo Prueba: {15 - days_passed} días restantes")
            _LAST_LICENSE_CHECK = now
            return _CACHED_LICENSE_STATUS
    except Exception as e:
        print(f"Error en validación de licencia: {e}")
    
    _CACHED_LICENSE_STATUS = (False, "Periodo de prueba finalizado")
    _LAST_LICENSE_CHECK = now
    return _CACHED_LICENSE_STATUS

def seed_data():
    if Unit.query.count() == 0:
        main_unit = Unit(name='Atención Central', code='CENTRAL')
        db.session.add(main_unit)
        db.session.commit()
        
        # Priorities (Standard for medical centers)
        db.session.add(Priority(name='Normal', weight=1, color='#ffffff'))
        db.session.add(Priority(name='Preferencial', weight=2, color='#fbbf24'))
        db.session.add(Priority(name='Urgente', weight=3, color='#ef4444'))
        
        # Services
        s1 = Service(name='Recepción', prefix='R', icon='📋')
        s2 = Service(name='Laboratorio', prefix='L', icon='🔬')
        s3 = Service(name='Rayos X', prefix='X', icon='☢️')
        db.session.add_all([s1, s2, s3])
        db.session.commit()
        
        # Default Counters
        c1 = Counter(name='Recepcion 1', type='reception', unit_id=main_unit.id)
        c1.services.append(s1)
        
        cons1 = Counter(name='Consultorio 1', type='consultation', unit_id=main_unit.id)
        cons1.services.append(s1)
        cons1.services.append(s2)
        cons1.services.append(s3)
        
        db.session.add_all([c1, cons1])
        db.session.commit()
        
    # Ensure Config keys exist
    configs = {
        'system_name': 'SGA Turnero Pro',
        'marquee_text': 'Bienvenidos al Centro Médico - Por favor aguarde su turno en la sala de espera.',
        'primary_color': '#6366f1',
        'logo_url': '',
        'counter_label': 'Puesto',
        'license_key': '',
        'trial_start_date': ''
    }
    for k, v in configs.items():
        if not Config.query.get(k):
            db.session.add(Config(key=k, value=v))
    
    db.session.commit()
    print("[OK] Seed Data and Configs synchronized")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# ================= MIDDLEWARE (PROTECCION) =================

@app.before_request
def restrict_access():
    # Exceptuamos rutas críticas de activación y archivos estáticos
    if request.path.startswith('/api/license') or \
       request.path.startswith('/static') or \
       request.path == '/activacion.html' or \
       request.path.endswith('.ico') or \
       request.path.endswith('.png'):
        return

    is_valid, message = check_license()
    if not is_valid:
        if request.path.startswith('/api/'):
            return jsonify({'error': 'LICENSE_EXPIRED', 'hwid': get_hwid(), 'message': message}), 403
        else:
            # Redirigir a página de activación si no es una API
            return render_template('activacion.html', hwid=get_hwid(), message=message)

# ================= ROUTES =================

@app.route('/api/license/status', methods=['GET'])
def license_status():
    is_valid, message = check_license()
    return jsonify({
        'hwid': get_hwid(),
        'is_valid': is_valid,
        'message': message
    })

@app.route('/api/license/activate', methods=['POST'])
def license_activate():
    data = request.json
    key = data.get('key', '').strip().upper()
    hwid = get_hwid()
    expected_key = hashlib.sha256((hwid + "SPINA_SECRET_2026").encode()).hexdigest()[:24].upper()
    
    if key == expected_key:
        cfg = Config.query.get('license_key')
        cfg.value = key
        db.session.commit()
        return jsonify({'success': True, 'message': 'Licencia activada permanentemente'})
    else:
        return jsonify({'success': False, 'message': 'Llave maestra incorrecta para este equipo'}), 400

@app.route('/activacion.html')
def page_activacion():
    return render_template('activacion.html', hwid=get_hwid())

@app.route('/api/config/full', methods=['GET'])
def get_full_config():
    configs = Config.query.all()
    data = {c.key: c.value for c in configs}
    return jsonify(data)

@app.route('/api/config/update', methods=['POST'])
def update_config():
    data = request.json # Dictionary of {key: value}
    for k, v in data.items():
        cfg = Config.query.get(k)
        if not cfg:
            cfg = Config(key=k)
            db.session.add(cfg)
        cfg.value = str(v)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    from sqlalchemy import func
    # Tickets by service
    by_service = db.session.query(Service.name, func.count(Ticket.id)).join(Ticket).group_by(Service.name).all()
    
    # Wait times (average in minutes)
    tickets = Ticket.query.filter(Ticket.called_at != None).all()
    avg_wait = 0
    if tickets:
        waits = [(t.called_at - t.created_at).total_seconds() / 60 for t in tickets]
        avg_wait = sum(waits) / len(waits)

    return jsonify({
        'by_service': dict(by_service),
        'avg_wait_mins': round(avg_wait, 1),
        'total_tickets': Ticket.query.count()
    })

@app.route('/')
def home(): return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def static_proxy(path): return send_from_directory('.', path)

# --- UNITS ---
@app.route('/api/units', methods=['GET'])
def get_units():
    return jsonify([u.to_dict() for u in Unit.query.all()])

@app.route('/api/units', methods=['POST'])
def create_unit():
    data = request.json
    db.session.add(Unit(name=data['name'], code=data['code']))
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/units/<int:id>', methods=['PUT', 'DELETE'])
def handle_unit(id):
    unit = Unit.query.get_or_404(id)
    if request.method == 'DELETE':
        # Evitar borrar la única sucursal o la principal de forma accidental
        if Unit.query.count() <= 1:
            return jsonify({'success': False, 'error': 'No se puede eliminar la única unidad existente.'}), 400
        db.session.delete(unit)
        db.session.commit()
        return jsonify({'success': True})
    
    data = request.json
    if 'name' in data: unit.name = data['name']
    if 'code' in data: unit.code = data['code']
    db.session.commit()
    return jsonify({'success': True})

# --- SERVICES ---
@app.route('/api/services', methods=['GET'])
def get_services():
    return jsonify([s.to_dict() for s in Service.query.all()])

@app.route('/api/services', methods=['POST'])
def create_service():
    data = request.json
    db.session.add(Service(name=data['name'], prefix=data['prefix'], icon=data.get('icon','📋')))
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/services/<int:id>', methods=['PUT', 'DELETE'])
def handle_service(id):
    svc = Service.query.get_or_404(id)
    if request.method == 'DELETE':
        db.session.delete(svc)
        db.session.commit()
        return jsonify({'success': True})
    
    data = request.json
    if 'name' in data: svc.name = data['name']
    if 'prefix' in data: svc.prefix = data['prefix']
    db.session.commit()
    return jsonify({'success': True})

# --- PRIORITIES ---
@app.route('/api/priorities', methods=['GET'])
def get_priorities():
    return jsonify([p.to_dict() for p in Priority.query.order_by(Priority.weight).all()])

# --- COUNTERS (GUICHES) ---
@app.route('/api/counters', methods=['GET'])
def get_counters():
    return jsonify([c.to_dict() for c in Counter.query.all()])

@app.route('/api/counters', methods=['POST'])
def create_counter():
    data = request.json
    if not data.get('name') or not data.get('unit_id'):
        return jsonify({'success': False, 'error': 'Nombre y Unidad son obligatorios'}), 400
        
    counter = Counter(
        name=data['name'], 
        unit_id=data['unit_id'],
        type=data.get('type', 'consultation')
    )
    
    # Link services
    if 'service_ids' in data:
        for sid in data['service_ids']:
            svc = Service.query.get(sid)
            if svc: counter.services.append(svc)
            
    db.session.add(counter)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/counters/<int:id>', methods=['PUT', 'DELETE'])
def handle_counter(id):
    counter = Counter.query.get_or_404(id)
    if request.method == 'DELETE':
        db.session.delete(counter)
        db.session.commit()
        return jsonify({'success': True})
    
    data = request.json
    if 'name' in data: counter.name = data['name']
    if 'unit_id' in data: counter.unit_id = data['unit_id']
    
    if 'service_ids' in data:
        counter.services = []
        for sid in data['service_ids']:
            svc = Service.query.get(sid)
            if svc: counter.services.append(svc)
            
    db.session.commit()
    return jsonify({'success': True})

# --- TICKETS ---

@app.route('/api/tickets/generate', methods=['POST'])
def generate_ticket():
    try:
        data = request.json
        if not data:
            return jsonify({'success': False, 'error': 'Datos faltantes'}), 400
            
        # Get service by ID or Name
        svc = None
        if 'service_id' in data:
            svc = Service.query.get(data['service_id'])
        
        if not svc and 'service' in data:
            svc = Service.query.filter_by(name=data['service']).first()

        if not svc:
            # Fallback a primer servicio disponible o crear uno
            svc = Service.query.first()
            if not svc:
                svc = Service(name='General', prefix='G')
                db.session.add(svc)
                db.session.commit()
        
        # Get or create default unit
        unit = Unit.query.first()
        if not unit:
            unit = Unit(name='Sede Central', code='SC')
            db.session.add(unit)
            db.session.commit()
        
        prio_obj = Priority.query.filter_by(name=data.get('priority', 'Normal')).first()
        if not prio_obj:
            prio_obj = Priority.query.filter_by(name='Normal').first()
        
        # Calculate daily sequence (robusto contra borrados)
        today = date.today()
        last_tkt = Ticket.query.filter(
            db.func.date(Ticket.created_at) == today,
            Ticket.service_id == svc.id
        ).order_by(Ticket.id.desc()).first()

        next_num = 1
        if last_tkt:
            try:
                # Intentar extraer el último número secuencial del código (ej: R005 -> 5)
                import re
                nums = re.findall(r'\d+', last_tkt.code)
                if nums:
                    next_num = int(nums[-1]) + 1
            except Exception:
                # Fallback al count si falla la extracción
                next_num = Ticket.query.filter(
                    db.func.date(Ticket.created_at) == today,
                    Ticket.service_id == svc.id
                ).count() + 1
        
        code = f"{svc.prefix}{next_num:03d}"
        
        import json
        meta = data.get('metadata', {})
        
        tkt = Ticket(
            unit_id=unit.id,
            code=code,
            service=svc,
            priority=prio_obj,
            status='waiting',
            metadata_json=json.dumps(meta)
        )
        db.session.add(tkt)
        db.session.commit()
        return jsonify(tkt.to_dict())
    except Exception as e:
        print(f"Error en generate_ticket: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

def init_defaults():
    """Ensure basic records exist in DB"""
    with app.app_context():
        # 1. Default Priority
        if not Priority.query.filter_by(name='Normal').first():
            normal = Priority(name='Normal', weight=1, color='#64748b')
            db.session.add(normal)
            db.session.commit()
            print("✓ Creada prioridad 'Normal' por defecto")

@app.route('/api/tickets/call_next', methods=['POST'])
def call_next():
    data = request.json
    counter_id = data.get('counter_id')
    
    counter = Counter.query.get(counter_id)
    if not counter: return jsonify({'error': 'Puesto no existe'}), 404
    
    eligible_services = [s.id for s in counter.services]
    
    # 1. PRIORIDAD: Buscar tickets asignados ESPECÍFICAMENTE a este puesto (Derivaciones directas)
    ticket = Ticket.query.filter(
        Ticket.counter_id == counter.id,
        Ticket.status == 'waiting'
    ).first()

    # 2. Si no hay asignados, buscar en la cola general de sus servicios
    if not ticket:
        import re
        # Base de la consulta
        query = Ticket.query.filter(
            Ticket.unit_id == counter.unit_id,
            Ticket.status == 'waiting',
            Ticket.counter_id == None,
            Ticket.service_id.in_(eligible_services)
        ).outerjoin(Priority)

        # Lógica de Equidad (Par/Impar) solicitada por el cliente
        # Detectar número del puesto para determinar paridad
        match = re.search(r'(\d+)$', counter.name or "")
        if match:
            counter_num = int(match.group(1))
            parity = counter_num % 2
            
            # Intentar primero con su paridad (Ej: Puesto 1 -> Tickets Impares)
            ticket = query.filter(Ticket.id % 2 == parity).order_by(
                db.func.coalesce(Priority.weight, 1).desc(), 
                Ticket.created_at.asc()
            ).first()
            
            # Si NO hay tickets de su paridad, tomar el que siga sea cual sea (para no trabar la fila)
            if not ticket:
                ticket = query.order_by(
                    db.func.coalesce(Priority.weight, 1).desc(), 
                    Ticket.created_at.asc()
                ).first()
        else:
            # Comportamiento estándar si el puesto no tiene número
            ticket = query.order_by(
                db.func.coalesce(Priority.weight, 1).desc(), 
                Ticket.created_at.asc()
            ).first()
    
    if ticket:
        ticket.status = 'calling'
        ticket.counter_id = counter.id
        ticket.called_at = datetime.now()
        db.session.commit()
        return jsonify({'success': True, 'ticket': ticket.to_dict()})
        
    return jsonify({'success': False, 'error': 'No hay pacientes esperando para los servicios que atiende este puesto.'}), 404

@app.route('/api/tickets/action', methods=['POST'])
def ticket_action():
    data = request.json
    ticket = Ticket.query.get(data['ticket_id'])
    if not ticket: return jsonify({'success': False, 'error': 'Ticket no encontrado'})
    
    action = data['action']
    if action == 'recall':
        ticket.called_at = datetime.utcnow()
    elif action == 'finish':
        ticket.status = 'completed'
        ticket.attention_end = datetime.now()
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/tickets/transfer', methods=['POST'])
def ticket_transfer():
    data = request.json
    ticket = Ticket.query.get(data['ticket_id'])
    if not ticket: return jsonify({'success': False, 'error': 'Ticket no encontrado'})

    new_service_name = data.get('new_service')
    new_counter_id = data.get('new_counter_id')
    
    if new_counter_id:
        cnt = Counter.query.get(new_counter_id)
        if not cnt: return jsonify({'success': False, 'error': 'Puesto no encontrado'})
        ticket.counter_id = cnt.id
        # Si derivamos a puesto, mantenemos el mismo servicio o elegimos el primero del puesto
        if not ticket.service_id or ticket.service_id not in [s.id for s in cnt.services]:
            if cnt.services: ticket.service_id = cnt.services[0].id
    elif new_service_name:
        svc = Service.query.filter_by(name=new_service_name).first()
        if not svc: return jsonify({'success': False, 'error': 'Servicio no encontrado'})
        ticket.service_id = svc.id
        ticket.counter_id = None
    else:
        return jsonify({'success': False, 'error': 'Falta destino de derivación'})

    ticket.status = 'waiting' # Vuelve a espera pero asignado si corresponde
    ticket.called_at = None
    
    db.session.commit()
    return jsonify({'success': True})

# --- PATIENTS & APPOINTMENTS ---
@app.route('/api/patients/search/<dni>', methods=['GET'])
def search_patient(dni):
    """Buscar paciente por DNI"""
    clean_dni = str(dni).strip()
    patient = Patient.query.filter_by(dni=clean_dni).first()
    if patient:
        return jsonify({'found': True, 'patient': patient.to_dict()})
    return jsonify({'found': False})

@app.route('/api/patients/search_name', methods=['GET'])
def search_patient_by_name():
    """Buscar paciente por nombre aproximado"""
    name = request.args.get('name', '').strip().upper()
    if not name or len(name) < 3:
        return jsonify({'found': False})
    
    # Búsqueda por nombre completo
    patients = Patient.query.all()
    for p in patients:
        full = f"{p.first_name} {p.last_name}".upper()
        if name == full or name in full or full in name:
            return jsonify({'found': True, 'patient': p.to_dict()})
            
    return jsonify({'found': False})

@app.route('/api/patients', methods=['POST'])
def create_patient():
    """Registrar nuevo paciente"""
    data = request.json
    clean_dni = str(data['dni']).strip()
    
    # Check if patient already exists
    existing = Patient.query.filter_by(dni=clean_dni).first()
    if existing:
        return jsonify({'error': 'Paciente ya registrado'}), 400
    
    patient = Patient(
        dni=clean_dni,
        first_name=data['first_name'],
        last_name=data['last_name'],
        phone=data.get('phone'),
        email=data.get('email')
    )
    db.session.add(patient)
    db.session.commit()
    
    return jsonify({'success': True, 'patient': patient.to_dict()})

@app.route('/api/appointments/list', methods=['GET'])
def list_appointments():
    """Listar turnos programados por fecha"""
    date_str = request.args.get('date')  # YYYY-MM-DD
    
    if not date_str:
        # Si no hay fecha, usar hoy
        target_date = date.today()
    else:
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            return jsonify({'error': 'Formato de fecha inválido'}), 400
    
    appointments = Appointment.query.filter_by(appointment_date=target_date).order_by(Appointment.appointment_time).all()
    return jsonify([appt.to_dict() for appt in appointments])

@app.route('/api/appointments', methods=['POST'])
def create_appointment():
    """Crear turno programado"""
    data = request.json
    clean_dni = str(data['dni']).strip()
    
    # Get or create patient
    patient = Patient.query.filter_by(dni=clean_dni).first()
    if not patient:
        return jsonify({'error': 'Paciente no encontrado. Regístrelo primero.'}), 400
    
    # Parse date
    try:
        appt_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    except:
        return jsonify({'error': 'Formato de fecha inválido'}), 400
    
    appointment = Appointment(
        patient_id=patient.id,
        service_id=data['service_id'],
        appointment_date=appt_date,
        appointment_time=data['time'],
        specialty=data.get('specialty'),
        notes=data.get('notes')
    )
    db.session.add(appointment)
    db.session.commit()
    
    return jsonify({'success': True, 'appointment': appointment.to_dict()})


@app.route('/api/external/sync', methods=['POST'])
def external_sync():
    """
    Endpoint para que sistemas externos (BlipDoc, etc) envíen datos de pacientes.
    Crea o actualiza el paciente y le asigna un turno para hoy.
    """
    data = request.json
    if not data: return jsonify({'error': 'No data'}), 400

    # Normalizar campos (acepta varias nomenclaturas comunes)
    dni = str(data.get('dni') or data.get('identity') or data.get('doc') or '').strip()
    full_name = data.get('name') or data.get('full_name') or f"{data.get('first_name','')} {data.get('last_name','')}".strip()
    service_id = data.get('service_id') or 1  # Por defecto servicio 1
    appt_time = data.get('time') or datetime.now().strftime("%H:%M")
    
    if not dni or not full_name:
        return jsonify({'error': 'DNI y Nombre son obligatorios'}), 400

    # 1. UPSERT PACIENTE (Lógica de unificación inteligente)
    patient = None
    if dni and dni != "0":
        patient = Patient.query.filter_by(dni=dni).first()
    
    # Si no lo encontramos por DNI real, buscamos si existe un "DNI 0" con el mismo nombre para unificar
    if not patient:
        parts = full_name.split(' ')
        fname = parts[0]
        lname = " ".join(parts[1:]) if len(parts) > 1 else "---"
        
        # Buscar por nombre exacto y DNI 0
        existing_anon = Patient.query.filter_by(first_name=fname, last_name=lname, dni="0").first()
        
        if existing_anon and dni and dni != "0":
            # ¡Encontramos al paciente! Le asignamos su DNI real
            existing_anon.dni = dni
            patient = existing_anon
            print(f"Unificando paciente anónimo: {full_name} -> DNI: {dni}")
        elif not existing_anon and (not dni or dni == "0"):
            # Es un paciente nuevo sin DNI aún
            patient = Patient(dni="0", first_name=fname, last_name=lname)
            db.session.add(patient)
        elif not patient and dni and dni != "0":
            # Es un paciente nuevo con DNI real
            patient = Patient(dni=dni, first_name=fname, last_name=lname)
            db.session.add(patient)
    
    db.session.commit()

    # 2. UPSERT TURNO PARA LA FECHA ESPECIFICADA
    # Intentar obtener fecha de los datos, sino usar hoy
    req_date = data.get('date')
    if req_date:
        try:
            # Aceptamos formatos YYYY-MM-DD o DD/MM/YYYY
            if '/' in req_date:
                target_date = datetime.strptime(req_date, "%d/%m/%Y").date()
            else:
                target_date = datetime.strptime(req_date, "%Y-%m-%d").date()
        except Exception as e:
            print(f"Error parseando fecha recibida ({req_date}): {e}")
            target_date = date.today()
    else:
        target_date = date.today()

    existing_appt = Appointment.query.filter_by(
        patient_id=patient.id, 
        appointment_date=target_date,
        status='scheduled'
    ).first()

    if not existing_appt:
        new_appt = Appointment(
            patient_id=patient.id,
            service_id=service_id,
            appointment_date=target_date,
            appointment_time=appt_time,
            specialty=data.get('specialty') or 'Consulta General',
            status='scheduled'
        )
        db.session.add(new_appt)
    else:
        # Si el turno ya existe, actualizar la hora por si cambió en BlipDoc
        existing_appt.appointment_time = appt_time
        existing_appt.specialty = data.get('specialty') or existing_appt.specialty
    
    db.session.commit()
    
    return jsonify({
        'success': True, 
        'message': 'Paciente y Turno sincronizados',
        'patient': patient.to_dict()
    })

@app.route('/api/appointments/today/<dni>', methods=['GET'])
def get_today_appointment(dni):
    """Buscar turno del día o próximo para un DNI"""
    clean_dni = str(dni).strip()
    print(f"Buscando turno para DNI: [{clean_dni}]")
    
    patient = Patient.query.filter_by(dni=clean_dni).first()
    if not patient:
        return jsonify({'found': False})
    
    today = date.today()
    now_time = datetime.now().time()
    
    # 1. Intentar buscar turnos para HOY
    # Ordenamos por hora para agarrar el más próximo
    appointments = Appointment.query.filter_by(
        patient_id=patient.id,
        appointment_date=today,
        status='scheduled'
    ).order_by(Appointment.appointment_time.asc()).all()
    
    for appt in appointments:
        # Convertir hora del turno (HH:MM) a objeto time para comparar
        try:
            appt_time = datetime.strptime(appt.appointment_time, "%H:%M").time()
            
            # Crear datetimes para calcular la diferencia en minutos
            dt_now = datetime.combine(today, now_time)
            dt_appt = datetime.combine(today, appt_time)
            
            diff_minutes = (dt_now - dt_appt).total_seconds() / 60
            
            # LÓGICA DE TOLERANCIA:
            # - Si el turno es en el futuro (diff_minutes < 0): Se acepta
            # - Si el turno ya pasó pero hace menos de 30 min (0 <= diff_minutes <= 30): Se acepta
            # - Si pasó más de 30 min: Se ignora y se busca el siguiente
            
            if diff_minutes <= 30:
                return jsonify({
                    'found': True,
                    'is_today': True,
                    'patient': patient.to_dict(),
                    'appointment': appt.to_dict()
                })
        except Exception as e:
            print(f"Error procesando hora del turno: {e}")
            continue
    
    # 2. Si no hay hoy, buscar el PRÓXIMO turno futuro
    next_appt = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date > today,
        Appointment.status == 'scheduled'
    ).order_by(Appointment.appointment_date.asc(), Appointment.appointment_time.asc()).first()
    
    if next_appt:
        return jsonify({
            'found': True,
            'is_today': False,
            'patient': patient.to_dict(),
            'appointment': next_appt.to_dict()
        })
    
    return jsonify({'found': False})

# --- STATE ---
@app.route('/api/state', methods=['GET'])
def state():
    today = date.today()
    unit_id = request.args.get('unit_id')
    
    query = Ticket.query.filter(db.func.date(Ticket.created_at) == today)
    if unit_id:
        query = query.filter_by(unit_id=unit_id)
        
    waiting = query.filter_by(status='waiting').order_by(Ticket.created_at).all()
    active = query.filter(Ticket.status.in_(['calling', 'serving'])).order_by(Ticket.called_at.desc()).all()
    history = query.filter_by(status='completed').order_by(Ticket.attention_end.desc()).limit(10).all()
    
    return jsonify({
        'queue': [t.to_dict() for t in waiting],
        'active': [t.to_dict() for t in active],
        'history': [t.to_dict() for t in history]
    })

# --- CONFIG / VIDEOS ---
@app.route('/api/config/videos', methods=['GET'])
def get_videos():
    import json
    cfg = Config.query.get('videos_playlist')
    if not cfg: return jsonify([])
    try:
        return jsonify(json.loads(cfg.value))
    except:
        return jsonify([])

@app.route('/api/config/videos', methods=['POST'])
def save_videos():
    import json
    data = request.json # Expects list of strings
    
    cfg = Config.query.get('videos_playlist')
    if not cfg:
        cfg = Config(key='videos_playlist')
        db.session.add(cfg)
    
    cfg.value = json.dumps(data)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/proxy/weather')
def proxy_weather():
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    print("DEBUG: [CLIMA] Solicitando datos a Open-Meteo...")
    
    try:
        # Open-Meteo es mucho más estable que wttr.in
        # Coordenadas de Buenos Aires: -34.6037, -58.3816
        url = 'https://api.open-meteo.com/v1/forecast?latitude=-34.6037&longitude=-58.3816&current_weather=true'
        res = requests.get(url, timeout=8, verify=False)
        
        if res.ok:
            data = res.json()
            curr = data.get('current_weather', {})
            temp = curr.get('temperature')
            code = curr.get('weathercode')
            
            # Mapeo simple de códigos de clima a emojis
            weather_map = {
                0: "☀️ Despejado", 1: "🌤️ Principalmente Despejado", 2: "⛅ Parcialmente Nublado", 3: "☁️ Nublado",
                45: "🌫️ Niebla", 48: "🌫️ Niebla", 51: "🌦️ Llovizna", 61: "🌧️ Lluvia", 71: "❄️ Nieve", 
                80: "🌧️ Chubascos", 95: "⚡ Tormenta"
            }
            desc = weather_map.get(code, "Despejado")
            
            result = f"Buenos Aires: {desc} {temp}°C"
            print(f"DEBUG: [CLIMA] Éxito Open-Meteo: {result}")
            return result
            
    except Exception as e:
        print(f"DEBUG: [CLIMA] Falló Open-Meteo: {e}")

    # Fallback ultra-rápido a wttr.in si el otro falla
    try:
        print("DEBUG: [CLIMA] Probando Fallback wttr.in...")
        res = requests.get('http://wttr.in/Buenos_Aires?format=3', timeout=5)
        if res.ok: return res.text.strip()
    except: pass
            
    return ""

@app.route('/api/proxy/news')
def proxy_news():
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    print("DEBUG: [PUENTE] Buscando Noticias...")
    try:
        # Google News es mucho más estable para el proxy
        rss_url = 'https://news.google.com/rss?hl=es-419&gl=AR&ceid=AR:es-419'
        api_url = f'https://api.rss2json.com/v1/api.json?rss_url={rss_url}'
        
        res = requests.get(api_url, timeout=12, verify=False)
        if res.ok:
            print("DEBUG: [PUENTE] Noticias obtenidas")
            return res.text
    except Exception as e:
        print(f"DEBUG: [PUENTE] Error Noticias: {e}")
    return jsonify({"status": "error", "items": []})

@app.route('/api/system/ip', methods=['GET'])
def system_ip():
    return jsonify({'ip': get_ip()})

@app.route('/api/system/backup', methods=['GET'])
def system_backup():
    """Descargar el archivo de la base de datos"""
    try:
        from flask import send_file
        if os.path.exists(DB_PATH):
            return send_file(DB_PATH, as_attachment=True)
        return jsonify({'error': 'Archivo de base de datos no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_ip():
    import socket
    ips = []
    try:
        # Detectar IP por conexión (más fiable para la interfaz de internet)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))
        ips.append(s.getsockname()[0])
        s.close()
    except:
        pass
    
    try:
        # Detectar todas las interfaces
        hostname = socket.gethostname()
        all_ips = socket.gethostbyname_ex(hostname)[2]
        for ip in all_ips:
            if not ip.startswith('127.') and ip not in ips:
                ips.append(ip)
    except:
        pass
        
    return ", ".join(ips) if ips else "127.0.0.1"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()

    local_ip = get_ip()
    print(f"\n=======================================================")
    print(f" SERVIDOR SGA INICIADO EN: http://{local_ip}:5001")
    print(f" ACCESO LOCAL: http://localhost:5001")
    print(f"=======================================================\n")
    # threaded=True es vital para atender múltiples tablets/EXEs a la vez
    app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
