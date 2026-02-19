import socket
import sys

def test_server_connection(ip, port=5001):
    """
    Prueba si el servidor está escuchando en la IP y puerto especificados
    """
    print(f"\n{'='*60}")
    print(f"DIAGNÓSTICO DE CONEXIÓN AL SERVIDOR")
    print(f"{'='*60}")
    print(f"IP Objetivo: {ip}")
    print(f"Puerto: {port}")
    print(f"{'='*60}\n")
    
    # Test 1: Ping básico de socket
    print("Test 1: Verificando si el puerto está abierto...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    
    try:
        result = sock.connect_ex((ip, port))
        if result == 0:
            print(f"✓ Puerto {port} está ABIERTO en {ip}")
            sock.close()
        else:
            print(f"✗ Puerto {port} está CERRADO en {ip}")
            print(f"  Código de error: {result}")
            sock.close()
            return False
    except socket.timeout:
        print(f"✗ TIMEOUT - El servidor no responde en {ip}:{port}")
        return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False
    
    # Test 2: Intentar hacer una petición HTTP simple
    print("\nTest 2: Intentando petición HTTP GET /api/services...")
    try:
        import urllib.request
        import json
        
        url = f"http://{ip}:{port}/api/services"
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Turnero-Diagnostic-Tool/1.0')
        
        with urllib.request.urlopen(req, timeout=10) as response:
            data = response.read()
            services = json.loads(data)
            print(f"✓ Servidor respondió correctamente")
            print(f"  Servicios encontrados: {len(services)}")
            if services:
                print(f"  Primer servicio: {services[0].get('name', 'N/A')}")
            return True
            
    except urllib.error.HTTPError as e:
        print(f"✗ Error HTTP {e.code}: {e.reason}")
        return False
    except urllib.error.URLError as e:
        print(f"✗ Error de URL: {e.reason}")
        return False
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python test_conexion.py <IP_DEL_SERVIDOR>")
        print("Ejemplo: python test_conexion.py 192.168.1.50")
        sys.exit(1)
    
    ip = sys.argv[1]
    success = test_server_connection(ip)
    
    print(f"\n{'='*60}")
    if success:
        print("RESULTADO: ✓ SERVIDOR ACCESIBLE")
    else:
        print("RESULTADO: ✗ SERVIDOR NO ACCESIBLE")
        print("\nPosibles causas:")
        print("1. El servidor no está ejecutándose")
        print("2. Firewall bloqueando el puerto 5001")
        print("3. IP incorrecta o dispositivos en redes diferentes")
        print("4. Aislamiento de clientes (AP Isolation) activado en el router")
    print(f"{'='*60}\n")
