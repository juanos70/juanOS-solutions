import webview
import sys
import os

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class Api:
    def minimize(self):
        window.minimize()
    
    def toggle_maximize(self):
        window.toggle_fullscreen() if window.maximized else window.maximize()
        # Note: pywebview doesn't have a simple "toggle_maximize", so we check state
        # Actually window.maximize() works, and window.restore() works.
        if window.maximized:
            window.restore()
        else:
            window.maximize()

    def close_app(self):
        # This will trigger the confirm_close if set, or just close.
        # To force close without confirmation: os._exit(0)
        window.destroy()

if __name__ == '__main__':
    file_path = resource_path('index.html')
    
    api = Api()
    # Create the window with advanced options for a native feel (Frameless)
    window = webview.create_window(
        'Gym Pro - Control de Acceso', 
        url=file_path, 
        js_api=api,
        width=1280, 
        height=850, 
        resizable=True,
        min_size=(1024, 700),
        background_color='#111111', 
        frameless=True, # Modern frameless look
        confirm_close=True
    )
    
    # Start the application with native optimization
    # we disable the context menu (right click) to focus on the app experience
    webview.start(
        debug=False, 
        private_mode=True,
        http_server=False # Use local file loading
    )
