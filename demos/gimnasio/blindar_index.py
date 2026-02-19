import base64
import os

def blindar():
    html_path = r"c:/Users/Administrator/.gemini/antigravity/scratch/GIMNASIO/GymAccessControl/index.html"
    
    # Leemos el archivo original (asumiendo que es UTF-8)
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Separamos el head del body
    head_end = content.find("</head>") + 7
    head = content[:head_end]
    
    # El body lo tomamos completo desde <body> hasta </body>
    body_start = content.find("<body>")
    body_end = content.rfind("</body>") + 7
    body_content = content[body_start:body_end]
    
    # Codificamos el body en Base64 (UTF-8)
    encoded_body = base64.b64encode(body_content.encode("utf-8")).decode("utf-8")
    
    blinded_content = head + f"""
<body>
    <div id="loading-armor" style="background:#111; color:#04d361; height:100vh; display:flex; flex-direction:column; align-items:center; justify-content:center; font-family:sans-serif; text-align:center;">
        <div style="font-size:3rem; margin-bottom:1rem; animation: pulse 1.5s infinite;">🛡️</div>
        <div style="letter-spacing:2px; font-weight:bold;">SISTEMA PROTEGIDO</div>
        <div style="font-size:0.7rem; color:#555; margin-top:10px;">Cifrando entorno de ejecución...</div>
    </div>
    <style>
        @keyframes pulse {{ 0% {{ opacity: 0.5; }} 50% {{ opacity: 1; }} 100% {{ opacity: 0.5; }} }}
    </style>
    <script>
        (function() {{
            try {{
                var _0xarmor = '{encoded_body}';
                
                // Función para decodificar UTF-8 correctamente desde Base64
                function b64ToUtf8(str) {{
                    return decodeURIComponent(atob(str).split('').map(function(c) {{
                        return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
                    }}).join(''));
                }}

                setTimeout(function() {{
                    var decoded = b64ToUtf8(_0xarmor);
                    
                    // Reemplazamos todo el body
                    document.documentElement.innerHTML = document.head.outerHTML + decoded;
                    
                    // IMPORTANTE: Los scripts inyectados con innerHTML no se ejecutan.
                    // Debemos recrearlos manualmente para que la app funcione.
                    var scripts = document.querySelectorAll('script');
                    scripts.forEach(function(oldScript) {{
                        if (oldScript.src || oldScript.innerText.length > 50) {{ // Solo scripts importantes
                            var newScript = document.createElement('script');
                            if (oldScript.src) {{
                                newScript.src = oldScript.src;
                            }} else {{
                                newScript.textContent = oldScript.textContent;
                            }}
                            document.body.appendChild(newScript);
                        }}
                    }});
                }}, 600);
            }} catch(e) {{
                console.error("Shield Error:", e);
                document.body.innerHTML = "Error de protección. Contacte al soporte.";
            }}
        }})();
    </script>
</body>
</html>
"""
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(blinded_content)
    print("¡Index Blindado con corrección de codificación y ejecución!")

if __name__ == "__main__":
    blindar()
