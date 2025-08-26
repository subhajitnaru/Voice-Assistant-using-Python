import os
import requests
from PIL import Image
from io import BytesIO
from time import sleep

# Replace this with your actual API key or set via environment
API_KEY = os.getenv("STABILITY_API_KEY") or "sk-kbeXLgccMgKkvN8xn8XzTdPpVLZsUQptAyyDbnOMvQl8TcDd"

API_URL = "https://api.stability.ai/v2beta/stable-image/generate/core"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "image/*",  # ✅ FIXED
}

os.makedirs("Data", exist_ok=True)

def generate_image(prompt, index):
    try:
        print(f"[Generating] Image {index} for prompt: {prompt}")

        files = {
            'prompt': (None, prompt),
            'model': (None, "stable-diffusion-xl-beta-v2-2-2"),
            'output_format': (None, 'png')
        }

        response = requests.post(API_URL, headers=headers, files=files)

        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            filename = f"Data/{prompt.replace(' ', '_')}{index}.png"
            image.save(filename)
            image.show()
            print(f"[✅ Saved] {filename}")
        else:
            print(f"[❌ Error {index}] {response.status_code}: {response.text}")
    except Exception as e:
        print(f"[❌ Exception {index}] {e}")

def generate_images(prompt):
    for i in range(1, 5):
        generate_image(prompt, i)
        sleep(1)

# Example usage
generate_images("Tony Stark in futuristic armor, cinematic lighting")
