import sqlite3
import os

db_path = 'turnero.db'

if not os.path.exists(db_path):
    print(f"Error: {db_path} no encontrado.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n--- TICKETS EN ESPERA ---")
    cursor.execute("""
        SELECT t.code, s.name, t.status, t.counter_id 
        FROM ticket t 
        JOIN service s ON t.service_id = s.id 
        WHERE t.status = 'waiting'
    """)
    rows = cursor.fetchall()
    if not rows:
        print("No hay tickets en espera.")
    for row in rows:
        print(f"Código: {row[0]} | Servicio: {row[1]} | Estado: {row[2]} | Puesto: {row[3]}")
    
    print("\n--- SERVICIOS CONFIGURADOS ---")
    cursor.execute("SELECT id, name FROM service")
    for row in cursor.fetchall():
        print(f"ID: {row[0]} | Nombre: {row[1]}")
        
    conn.close()
