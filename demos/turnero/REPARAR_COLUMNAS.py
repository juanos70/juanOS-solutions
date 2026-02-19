import sqlite3
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'turnero.db')

def repair():
    print(f"Conectando a la base de datos en: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Intentar agregar la columna metadata_json a la tabla ticket
        print("Intentando agregar columna 'metadata_json' a la tabla 'ticket'...")
        cursor.execute("ALTER TABLE ticket ADD COLUMN metadata_json TEXT")
        conn.commit()
        print("✅ Columna 'metadata_json' agregada con éxito.")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
            print("ℹ️ La columna 'metadata_json' ya existía.")
        else:
            print(f"❌ Error al agregar columna: {e}")
            
    conn.close()
    print("\nProceso finalizado. Ya puedes cerrar esta ventana y usar el sistema.")

if __name__ == '__main__':
    repair()
