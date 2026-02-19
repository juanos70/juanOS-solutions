import os
import sys
from PIL import Image

def create_icon():
    try:
        if os.path.exists('logo_spina.ico'):
            print("logo_spina.ico already exists.")
            return

        img = Image.open('logo_spina.png')
        img.save('logo_spina.ico', format='ICO', sizes=[(256, 256)])
        print("Created logo_spina.ico")
    except Exception as e:
        print(f"Error creating icon: {e}")

if __name__ == '__main__':
    create_icon()
