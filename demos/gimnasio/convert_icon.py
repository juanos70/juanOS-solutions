from PIL import Image
import os

input_path = r"C:/Users/Administrator/.gemini/antigravity/brain/279ce9fd-0d38-4785-b7df-215000e815f7/gym_pro_icon_1768508878451.png"
output_path = r"c:/Users/Administrator/.gemini/antigravity/scratch/GIMNASIO/GymAccessControl/icon.ico"

if os.path.exists(input_path):
    img = Image.open(input_path)
    # Resize if needed, though ICO can hold multiple sizes
    img.save(output_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"Icon created at {output_path}")
else:
    print(f"File not found: {input_path}")
