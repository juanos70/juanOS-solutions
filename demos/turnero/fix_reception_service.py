import sqlite3
import os

db_path = 'turnero.db'

if not os.path.exists(db_path):
    print(f"Error: {db_path} no encontrado.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Asegurar que existe el servicio "Recepción"
    cursor.execute("SELECT id FROM service WHERE name='Recepción'")
    row = cursor.fetchone()
    if not row:
        print("Creando servicio 'Recepción'...")
        cursor.execute("INSERT INTO service (name, prefix, icon, active) VALUES ('Recepción', 'R', '📋', 1)")
        reception_service_id = cursor.lastrowid
    else:
        reception_service_id = row[0]
        print(f"Servicio 'Recepción' ya existe (ID: {reception_service_id})")

    # 2. Asegurar que los puestos de tipo 'reception' tengan asignado este servicio
    cursor.execute("SELECT id FROM counter WHERE type='reception'")
    reception_counters = cursor.fetchall()
    for (cnt_id,) in reception_counters:
        # Verificar si ya está vinculado
        cursor.execute("SELECT 1 FROM counter_services WHERE counter_id = ? AND service_id = ?", (cnt_id, reception_service_id))
        if not cursor.fetchone():
            print(f"Vinculando servicio Recepción al puesto ID: {cnt_id}")
            cursor.execute("INSERT INTO counter_services (counter_id, service_id) VALUES (?, ?)", (cnt_id, reception_service_id))

    # 3. OPCIONAL: Convertir tickets huérfanos a "Recepción" para que aparezcan ahora
    # Solo si el usuario quiere que "todo empiece por recepción"
    print("Actualizando tickets en espera para que sean de 'Recepción'...")
    cursor.execute("UPDATE ticket SET service_id = ? WHERE status = 'waiting' AND counter_id IS NULL", (reception_service_id,))
    
    conn.commit()
    conn.close()
    print("✓ Sincronización de servicios completada.")
