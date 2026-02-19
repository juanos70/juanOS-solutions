import sqlite3
from datetime import date

conn = sqlite3.connect('turnero.db')
cursor = conn.cursor()

dni = "21874683"
fecha_hoy = date.today()

print("=" * 70)
print(f"VERIFICACIÓN COMPLETA - DNI: {dni}")
print(f"Fecha del sistema: {fecha_hoy}")
print("=" * 70)

# 1. Buscar paciente
cursor.execute('SELECT id, dni, first_name, last_name FROM patient WHERE dni = ?', (dni,))
paciente = cursor.fetchone()

if not paciente:
    print(f"\n❌ ERROR: No existe paciente con DNI {dni}")
    conn.close()
    exit(1)

print(f"\n✅ PACIENTE ENCONTRADO:")
print(f"   ID: {paciente[0]}")
print(f"   DNI: {paciente[1]}")
print(f"   Nombre: {paciente[2]} {paciente[3]}")

# 2. Buscar turnos para HOY
cursor.execute('''
    SELECT id, appointment_date, appointment_time, specialty, status, service_id
    FROM appointment 
    WHERE patient_id = ? AND appointment_date = ? AND status = 'scheduled'
''', (paciente[0], fecha_hoy))

turno_hoy = cursor.fetchone()

if turno_hoy:
    print(f"\n✅ TURNO PARA HOY ENCONTRADO:")
    print(f"   ID: {turno_hoy[0]}")
    print(f"   Fecha: {turno_hoy[1]}")
    print(f"   Hora: {turno_hoy[2]}")
    print(f"   Especialidad: {turno_hoy[3]}")
    print(f"   Estado: {turno_hoy[4]}")
    print(f"   Service ID: {turno_hoy[5]}")
    
    # Verificar el servicio
    cursor.execute('SELECT id, name FROM service WHERE id = ?', (turno_hoy[5],))
    servicio = cursor.fetchone()
    if servicio:
        print(f"   Servicio: {servicio[1]}")
    
    print("\n" + "=" * 70)
    print("SIMULACIÓN DE BÚSQUEDA DEL KIOSCO")
    print("=" * 70)
    
    # Simular exactamente lo que hace el endpoint /api/appointments/today/<dni>
    print(f"\nEndpoint: GET /api/appointments/today/{dni}")
    print(f"Buscando paciente con DNI: {dni}")
    print(f"Paciente encontrado: {paciente[2]} {paciente[3]}")
    print(f"Buscando turnos para fecha: {fecha_hoy}")
    
    if turno_hoy:
        print(f"\n✅ RESULTADO ESPERADO EN EL KIOSCO:")
        print(f"   found: True")
        print(f"   is_today: True")
        print(f"   patient: {paciente[2]} {paciente[3]}")
        print(f"   appointment:")
        print(f"     - date: {turno_hoy[1]}")
        print(f"     - time: {turno_hoy[2]}")
        print(f"     - specialty: {turno_hoy[3]}")
        print("\n🎯 El kiosco DEBERÍA mostrar:")
        print(f"   Nombre: {paciente[2]} {paciente[3]}")
        print(f"   Hora: {turno_hoy[2]}")
else:
    print(f"\n❌ NO HAY TURNO PARA HOY ({fecha_hoy})")
    
    # Buscar todos los turnos del paciente
    cursor.execute('''
        SELECT appointment_date, appointment_time, specialty 
        FROM appointment 
        WHERE patient_id = ?
        ORDER BY appointment_date
    ''', (paciente[0],))
    
    todos_turnos = cursor.fetchall()
    if todos_turnos:
        print(f"\n📅 TURNOS REGISTRADOS PARA ESTE PACIENTE:")
        for t in todos_turnos:
            print(f"   - {t[0]} a las {t[1]} ({t[2]})")

conn.close()
