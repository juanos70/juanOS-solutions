# SOLUCIÓN: APKs no se conectan al Servidor APK

## 🔍 Diagnóstico Final

**Problema Identificado:**
- ✅ Las APKs cliente SÍ se conectan al servidor .exe (PC)
- ❌ Las APKs cliente NO se conectan al servidor APK (Android)
- ✅ El navegador de Android SÍ se conecta al servidor APK

**Conclusión:** El problema NO es de las APKs cliente, sino del **Servidor APK** que no está aceptando conexiones externas correctamente.

## 🛠️ Cambios Realizados

### 1. AndroidManifest.xml (Servidor APK)
**Archivo:** `android_servidor/app/src/main/AndroidManifest.xml`

**Agregados permisos WiFi:**
```xml
<uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />
<uses-permission android:name="android.permission.CHANGE_WIFI_STATE" />
```

**Razón:** Android necesita estos permisos para que Flask pueda hacer bind a la interfaz WiFi.

### 2. main.py (Servidor APK)
**Archivo:** `android_servidor/app/src/main/python/main.py`

**Cambios:**
- ✅ Desactivado `debug=True` → `debug=False` (evita restricciones de seguridad)
- ✅ Agregado `processes=1` (evita conflictos en Android)
- ✅ Agregada detección y muestra de todas las IPs disponibles

**Razón:** Flask en modo debug tiene restricciones adicionales en Android.

### 3. server.py
**Archivo:** `android_servidor/app/src/main/python/server.py`

**Cambios:**
- ✅ Simplificada detección de rutas para Android
- ✅ Agregados headers CORS manuales
- ✅ Mejorado logging para diagnóstico

## 📋 Archivos que Necesitan Recompilación

**SOLO el Servidor APK:**
```
android_servidor/
```

**NO necesitas recompilar las APKs cliente** (atencion, consultorio, kiosk, monitor, recepcion)

## 🚀 Cómo Recompilar el Servidor APK

### Opción 1: Android Studio (Recomendado)
1. Abre Android Studio
2. File → Open → `c:\Users\Administrator\.gemini\antigravity\scratch\turnero\android_servidor`
3. Espera a que sincronice (puede tardar 2-5 minutos)
4. Build → Build Bundle(s) / APK(s) → Build APK(s)
5. Espera a que compile (3-5 minutos)
6. La APK estará en: `app/build/outputs/apk/debug/app-debug.apk`

### Opción 2: Instalar Gradle
Si no tienes Android Studio, ejecuta en PowerShell (como Administrador):

```powershell
# Descargar Gradle
$gradleUrl = "https://services.gradle.org/distributions/gradle-8.5-bin.zip"
Invoke-WebRequest -Uri $gradleUrl -OutFile "$env:TEMP\gradle.zip"

# Extraer
Expand-Archive -Path "$env:TEMP\gradle.zip" -DestinationPath "C:\Gradle" -Force

# Agregar al PATH (permanente)
[Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Gradle\gradle-8.5\bin", "Machine")

# Recargar PATH en la sesión actual
$env:Path += ";C:\Gradle\gradle-8.5\bin"

# Compilar
cd c:\Users\Administrator\.gemini\antigravity\scratch\turnero\android_servidor
gradle wrapper
gradlew assembleDebug
```

## ✅ Verificación Post-Compilación

Después de instalar la nueva APK del servidor:

1. **Abre el Servidor APK** en la tablet
2. **Verifica que muestre las IPs** en la pantalla de inicio
3. **Desde otra tablet**, abre el navegador y ve a: `http://192.168.100.5:5001/api/services`
4. **Deberías ver** una respuesta JSON con los servicios

Si eso funciona, entonces las APKs cliente también se conectarán.

## 🐛 Si Sigue Sin Funcionar

Ejecuta este test desde la PC mientras el servidor APK está ejecutándose:

```bash
cd c:\Users\Administrator\.gemini\antigravity\scratch\turnero
python test_binding.py
```

Esto te dirá si el servidor está haciendo bind correctamente a todas las interfaces.

## 📞 Contacto

Si después de recompilar el servidor APK sigue sin funcionar, necesitaremos:
1. Los logs de logcat del servidor APK
2. Verificar el firewall de Android
3. Probar con un puerto diferente (ej: 8080)
