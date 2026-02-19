import base64
import os

def blindar_portable():
    html_path = r"c:/Users/Administrator/.gemini/antigravity/scratch/GIMNASIO/GymAccessControl/GymPro_Portable.html"
    
    # 1. Leemos el archivo original
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 2. Separamos el Head y el Body
    head_end = content.find("</head>") + 7
    head = content[:head_end]
    
    body_start = content.find("<body>")
    body_end = content.rfind("</body>") + 7
    body_content = content[body_start:body_end]
    
    # 3. Codificamos el Body en Base64
    encoded_body = base64.b64encode(body_content.encode("utf-8")).decode("utf-8")
    
    # 4. Generamos el archivo blindado
    blinded_content = head + f"""
<body>
    <!-- Pantalla de Carga de Blindaje -->
    <div id="loading-armor" style="background:#111; color:#04d361; height:100vh; display:flex; flex-direction:column; align-items:center; justify-content:center; font-family:sans-serif; text-align:center;">
        <div style="font-size:3rem; margin-bottom:1rem; animation: pulse 1.5s infinite;">🛡️</div>
        <div style="letter-spacing:2px; font-weight:bold;">PORTABLE PROTEGIDO</div>
        <div style="font-size:0.7rem; color:#555; margin-top:10px;">Desencriptando entorno seguro...</div>
    </div>
    <style>
        @keyframes pulse {{ 0% {{ opacity: 0.5; }} 50% {{ opacity: 1; }} 100% {{ opacity: 0.5; }} }}
    </style>
    <script>
        (function() {{
            try {{
                var _0xarmor = '{encoded_body}';
                
                function b64ToUtf8(str) {{
                    return decodeURIComponent(atob(str).split('').map(function(c) {{
                        return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
                    }}).join(''));
                }}

                setTimeout(function() {{
                    var decoded = b64ToUtf8(_0xarmor);
                    
                    // Reyectamos el contenido decodificado
                    document.documentElement.innerHTML = document.head.outerHTML + decoded;
                    
                    // Re-ejecutamos los scripts para que la interactividad funcione
                    var scripts = document.querySelectorAll('script');
                    scripts.forEach(function(oldScript) {{
                        if (oldScript.innerText.length > 50 || oldScript.src) {{
                            var newScript = document.createElement('script');
                            if (oldScript.src) {{
                                newScript.src = oldScript.src;
                            }} else {{
                                newScript.textContent = oldScript.textContent;
                            }}
                            document.body.appendChild(newScript);
                        }}
                    }});
                }}, 800);
            }} catch(e) {{
                console.error("Shield Error:", e);
                document.body.innerHTML = "Error de protección.";
            }}
        }})();

        // Protección extra contra inspección simple
        document.addEventListener('contextmenu', e => e.preventDefault());
        document.onkeydown = function(e) {{
            if (e.keyCode == 123 || (e.ctrlKey && e.shiftKey && e.keyCode == 73)) return false;
        }};
    </script>
</body>
</html>
"""
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(blinded_content)
    print("¡GymPro Portable ha sido Blindado con éxito!")

if __name__ == "__main__":
    blindar_portable()
