import requests
import json
from datetime import date

# Datos del paciente
dni = "21874683"
nombre = "PACIENTE PRUEBA"  # Cambia esto por el nombre real
hora = "18:45"
fecha_hoy = date.today().strftime("%d/%m/%Y")

print("=" * 70)
print("PROBANDO ENDPOINT DE SINCRONIZACIÓN")
print("=" * 70)

url = "http://localhost:5001/api/external/sync"

payload = {
    "dni": dni,
    "name": nombre,
    "time": hora,
    "date": fecha_hoy,
    "specialty": "Sincro BlipDoc"
}

print(f"\n📤 ENVIANDO DATOS:")
print(json.dumps(payload, indent=2))

try:
    response = requests.post(url, json=payload, timeout=5)
    
    print(f"\n📥 RESPUESTA DEL SERVIDOR:")
    print(f"   Status Code: {response.status_code}")
    print(f"   Contenido: {response.text}")
    
    if response.status_code == 200:
        print("\n✅ SINCRONIZACIÓN EXITOSA")
        print("\n🎯 Ahora prueba en el kiosco ingresando el DNI: " + dni)
    else:
        print("\n❌ ERROR EN LA SINCRONIZACIÓN")
        
except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: No se pudo conectar al servidor")
    print("   Verifica que el servidor esté corriendo en http://localhost:5001")
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
