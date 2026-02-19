import re
import base64

# Read the file
with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Extract the base64 string
match = re.search(r"var _0xarmor = '(.*?)';", content)
if match:
    encoded = match.group(1)
    # Decode
    decoded_bytes = base64.b64decode(encoded)
    decoded_str = decoded_bytes.decode('utf-8')
    
    # Create clean HTML
    # We take the head from the original, but remove the shield script
    head_match = re.search(r"(<head>.*?</head>)", content, re.DOTALL)
    if head_match:
        head = head_match.group(1)
        # Remove the shield script from head (optional, but cleaner)
        # The shield script is the one with _0xarmor
        # For simplicity, we just construct a new HTML with the same link/style tags
        
        # Actually, let's just make a new file that is:
        # <!DOCTYPE html>
        # <html lang="es">
        # <head> ... (cleaned) ... </head>
        # <body> ... (decoded) ... </body>
        # </html>
        
        # Let's clean the head manually in the script:
        clean_head = re.sub(r'<script>.*?_0xarmor.*?</script>', '', head, flags=re.DOTALL)
        
        # The decoded string starts with <body>, so we need to remove the original <body> tag if we wrap it?
        # The decoded string is "<body>...</body>" (full body) or just content?
        # Looking at base64 "PGJvZHk+" -> "<body>"
        # So decoded_str INCLUDES the <body> tags.
        
        final_html = f"""<!DOCTYPE html>
<html lang="es">
{clean_head}
{decoded_str}
</html>"""
        
        with open('index_cleaned.html', 'w', encoding='utf-8') as out:
            out.write(final_html)
        print("Successfully decoded index.html to index_cleaned.html")
    else:
        print("Could not find head")
else:
    print("Could not find _0xarmor variable")
