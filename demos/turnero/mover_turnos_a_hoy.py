import sqlite3
from datetime import date

conn = sqlite3.connect('turnero.db')
cursor = conn.cursor()

hoy = date(2026, 2, 8)
manana = date(2026, 2, 9)

print("=" * 70)
print("MOVER TURNOS DE MAÑANA A HOY")
print("=" * 70)

# Mostrar turnos que se van a mover
cursor.execute('''
    SELECT p.dni, p.first_name, p.last_name, a.appointment_time, a.id
    FROM appointment a
    JOIN patient p ON a.patient_id = p.id
    WHERE a.appointment_date = ?
    ORDER BY a.appointment_time
''', (manana,))

turnos = cursor.fetchall()

if not turnos:
    print(f"\n⚠️ No hay turnos para mover desde {manana}")
    conn.close()
    exit(0)

print(f"\n📋 TURNOS A MOVER DE {manana} → {hoy}:")
print(f"   Total: {len(turnos)}")
for t in turnos:
    print(f"   - DNI: {t[0]} | {t[1]} {t[2]} | {t[3]}")

# Confirmar
print(f"\n¿Mover estos {len(turnos)} turnos a HOY ({hoy})?")
print("Presiona ENTER para continuar o Ctrl+C para cancelar...")
input()

# Mover los turnos
cursor.execute('''
    UPDATE appointment 
    SET appointment_date = ?
    WHERE appointment_date = ?
''', (hoy, manana))

conn.commit()

print(f"\n✅ {cursor.rowcount} turnos movidos exitosamente")

# Verificar
cursor.execute('''
    SELECT p.dni, p.first_name, p.last_name, a.appointment_time
    FROM appointment a
    JOIN patient p ON a.patient_id = p.id
    WHERE a.appointment_date = ?
    ORDER BY a.appointment_time
''', (hoy,))

turnos_hoy = cursor.fetchall()

print(f"\n📅 TURNOS PARA HOY ({hoy}):")
for t in turnos_hoy:
    print(f"   - DNI: {t[0]} | {t[1]} {t[2]} | {t[3]}")

print("\n🎯 Ahora puedes probar en el kiosco con estos DNIs")

conn.close()
