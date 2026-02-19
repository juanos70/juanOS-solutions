import sqlite3
from datetime import date, timedelta

conn = sqlite3.connect('turnero.db')
cursor = conn.cursor()

# Hoy es 8/2, mañana es 9/2
hoy = date(2026, 2, 8)  # Domingo
manana = date(2026, 2, 9)  # Lunes

print("=" * 70)
print("DIAGNÓSTICO: TURNOS PARA MAÑANA")
print("=" * 70)
print(f"HOY: {hoy} (Domingo)")
print(f"MAÑANA: {manana} (Lunes)")

# Buscar turnos para mañana (9/2)
cursor.execute('''
    SELECT p.dni, p.first_name, p.last_name, a.appointment_time, a.specialty
    FROM appointment a
    JOIN patient p ON a.patient_id = p.id
    WHERE a.appointment_date = ?
    ORDER BY a.appointment_time
''', (manana,))

turnos_manana = cursor.fetchall()

if turnos_manana:
    print(f"\n✅ TURNOS REGISTRADOS PARA MAÑANA ({manana}):")
    print(f"   Total: {len(turnos_manana)}")
    for t in turnos_manana:
        print(f"   - DNI: {t[0]} | {t[1]} {t[2]} | {t[3]} | {t[4]}")
else:
    print(f"\n❌ NO HAY TURNOS PARA MAÑANA ({manana})")

# Buscar turnos para hoy (8/2)
cursor.execute('''
    SELECT p.dni, p.first_name, p.last_name, a.appointment_time
    FROM appointment a
    JOIN patient p ON a.patient_id = p.id
    WHERE a.appointment_date = ?
''', (hoy,))

turnos_hoy = cursor.fetchall()

if turnos_hoy:
    print(f"\n📅 TURNOS PARA HOY ({hoy}):")
    for t in turnos_hoy:
        print(f"   - DNI: {t[0]} | {t[1]} {t[2]} | {t[3]}")
else:
    print(f"\n⚠️ NO HAY TURNOS PARA HOY ({hoy})")

print("\n" + "=" * 70)
print("PROBLEMA IDENTIFICADO")
print("=" * 70)
print("""
El KIOSCO busca turnos solo para HOY (8/2).
Los turnos están registrados para MAÑANA (9/2).

Por eso no aparecen en el kiosco.
""")

print("=" * 70)
print("SOLUCIONES")
print("=" * 70)
print("""
OPCIÓN 1: Cambiar la fecha del sistema a 9/2
   - Adelanta la fecha de Windows a 9/2/2026
   - Reinicia el servidor Python
   - Prueba en el kiosco

OPCIÓN 2: Cambiar las fechas de los turnos a HOY (8/2)
   - Ejecuta el script de actualización de fechas
   - Los turnos se moverán a hoy

OPCIÓN 3: Modificar el kiosco para mostrar turnos futuros
   - Cambiar la lógica del kiosco
   - Permitir buscar turnos de mañana también
""")

conn.close()
