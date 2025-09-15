from PIL import Image
import os

def compress_image(input_path, output_path, target_size):
    img = Image.open(input_path).convert("RGB")
    quality = 95

    # Try reducing quality first
    img.save(output_path, optimize=True, quality=quality)

    while os.path.getsize(output_path) > target_size and quality > 10:
        quality -= 5
        img.save(output_path, optimize=True, quality=quality)

    # If size still too large, reduce resolution and retry
    if os.path.getsize(output_path) > target_size:
        width, height = img.size
        while os.path.getsize(output_path) > target_size and width > 100 and height > 100:
            width = int(width * 0.9)
            height = int(height * 0.9)
            resized_img = img.resize((width, height), Image.LANCZOS)
            resized_img.save(output_path, optimize=True, quality=quality)

