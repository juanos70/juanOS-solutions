import sqlite3
import os

db_path = 'turnero.db'

if not os.path.exists(db_path):
    print(f"Error: {db_path} no encontrado.")
else:
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Intentar agregar la columna 'type'
        print("Agregando columna 'type' a la tabla 'counter'...")
        cursor.execute("ALTER TABLE counter ADD COLUMN type VARCHAR(20) DEFAULT 'consultation'")
        
        # Por seguridad, actualizamos los existentes. 
        # Si el nombre contiene 'recepcion', lo marcamos como tal
        cursor.execute("UPDATE counter SET type = 'reception' WHERE LOWER(name) LIKE '%recep%'")
        
        conn.commit()
        print("✓ Columna 'type' agregada con éxito.")
        
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower():
            print("! La columna 'type' ya existe.")
        else:
            print(f"Error operativo: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
