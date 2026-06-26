import os
from PIL import Image, ImageDraw, ImageFont


def generate_watermark_layer(width: int, height: int, text = "WATERMARK") -> Image.Image:
    watermark_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark_layer)

    font_size = max(20, int(width * 0.05))

    try:
        font = ImageFont.truetype("Arial.ttf", font_size)
    except IOError:
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", font_size)
        except IOError:
            try:
                font = ImageFont.load_default(size=font_size)
            except TypeError:
                font = ImageFont.load_default()

    try:
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        text_width = right - left
        text_height = bottom - top
    except AttributeError:
        text_width = len(text) * font_size // 2
        text_height = font_size

    text_position = (width - text_width - 30, height - text_height - 30)

    draw.text(text_position, text, fill=(255, 255, 255, 130), font=font)

    return watermark_layer


def apply_watermark(image_path: str, output_path: str, text: str = "WATERMARK"):
    base_image = Image.open(image_path).convert("RGBA")

    watermark_layer = generate_watermark_layer(base_image.width, base_image.height, text)

    composite = Image.alpha_composite(base_image, watermark_layer)

    ext = os.path.splitext(output_path)[1].lower()
    fmt = "JPEG"
    if ext == ".png":
        fmt = "PNG"
    elif ext in [".jpg", ".jpeg"]:
        fmt = "JPEG"

    if fmt == "JPEG":
        composite = composite.convert("RGB")

    composite.save(output_path, fmt)
