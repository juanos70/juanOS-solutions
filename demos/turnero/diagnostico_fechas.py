import sqlite3
from datetime import date, datetime, timedelta

conn = sqlite3.connect('turnero.db')
cursor = conn.cursor()

dni = "21874683"

print("=" * 70)
print("DIAGNÓSTICO DE FECHAS")
print("=" * 70)

# Fecha actual del sistema
fecha_sistema = date.today()
print(f"\n📅 Fecha del sistema: {fecha_sistema} ({fecha_sistema.strftime('%A, %d/%m/%Y')})")

# Buscar el paciente
cursor.execute('SELECT id, dni, first_name, last_name FROM patient WHERE dni = ?', (dni,))
paciente = cursor.fetchone()

if paciente:
    print(f"\n✅ PACIENTE ENCONTRADO:")
    print(f"   DNI: {paciente[1]}")
    print(f"   Nombre: {paciente[2]} {paciente[3]}")
    
    # Buscar TODOS los turnos del paciente
    cursor.execute('''
        SELECT id, appointment_date, appointment_time, specialty, status 
        FROM appointment 
        WHERE patient_id = ?
        ORDER BY appointment_date, appointment_time
    ''', (paciente[0],))
    
    turnos = cursor.fetchall()
    
    if turnos:
        print(f"\n📅 TODOS LOS TURNOS DEL PACIENTE:")
        for turno in turnos:
            fecha_turno = datetime.strptime(turno[1], '%Y-%m-%d').date()
            es_hoy = fecha_turno == fecha_sistema
            es_manana = fecha_turno == fecha_sistema + timedelta(days=1)
            
            marcador = ""
            if es_hoy:
                marcador = " ← HOY"
            elif es_manana:
                marcador = " ← MAÑANA"
            
            print(f"   - Fecha: {turno[1]} ({fecha_turno.strftime('%A')}){marcador}")
            print(f"     Hora: {turno[2]} | Estado: {turno[4]} | Especialidad: {turno[3]}")
    else:
        print("\n❌ NO HAY TURNOS PARA ESTE PACIENTE")
else:
    print(f"\n❌ NO SE ENCONTRÓ PACIENTE CON DNI: {dni}")

print("\n" + "=" * 70)
print("SOLUCIÓN")
print("=" * 70)

if paciente and turnos:
    # Verificar si hay turno para hoy
    cursor.execute('''
        SELECT appointment_date, appointment_time 
        FROM appointment 
        WHERE patient_id = ? AND appointment_date = ?
    ''', (paciente[0], fecha_sistema))
    
    turno_hoy = cursor.fetchone()
    
    if turno_hoy:
        print(f"\n✅ El paciente TIENE turno para HOY ({fecha_sistema})")
        print(f"   Hora: {turno_hoy[1]}")
        print("\n🎯 El kiosco debería mostrarlo correctamente.")
    else:
        print(f"\n⚠️ El paciente NO tiene turno para HOY ({fecha_sistema})")
        print("\n💡 OPCIONES:")
        print("   1. Cambiar la fecha del turno a HOY")
        print("   2. Adelantar la fecha del sistema a la fecha del turno")
        print("   3. Modificar el kiosco para mostrar turnos futuros")
        
        # Ofrecer cambiar la fecha
        print("\n¿Quieres cambiar la fecha del turno a HOY? (Ejecuta el script de actualización)")

conn.close()
