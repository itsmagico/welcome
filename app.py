from flask import Flask, request, send_file
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO
import os

app = Flask(__name__)

BASE_IMAGE_PATH = "welcome.jpg"
FONT_PATH = "/storage/emulated/0/aaa/fonts/Montserrat-Bold.ttf"  # caminho da fonte

@app.route("/welcome")
def welcome():
    image_url = request.args.get("url")
    if not image_url:
        return {"error": "Faltando parâmetro 'url'"}, 400

    # Carregar imagem de fundo
    base_img = Image.open(BASE_IMAGE_PATH).convert("RGBA")

    # Baixar avatar
    response = requests.get(image_url)
    user_img_bytes = BytesIO(response.content)

    # Abrir imagem e converter WEBP para PNG se necessário
    try:
        user_img = Image.open(user_img_bytes).convert("RGBA")
    except Exception as e:
        return {"error": f"Não foi possível abrir a imagem: {e}"}, 400

    # Redimensionar e recortar em círculo (avatar maior)
    size = (250, 250)
    user_img = user_img.resize(size)
    mask = Image.new("L", size, 0)
    draw_mask = ImageDraw.Draw(mask)
    draw_mask.ellipse((0, 0, size[0], size[1]), fill=255)
    user_img.putalpha(mask)

    # Colar avatar no centro
    x = (base_img.width - user_img.width) // 2
    y = (base_img.height // 2) - 200
    base_img.paste(user_img, (x, y), user_img)

    # Texto "BEM VINDO" grande e grosso
    draw = ImageDraw.Draw(base_img)
    if os.path.exists(FONT_PATH):
        font = ImageFont.truetype(FONT_PATH, 130)
    else:
        font = ImageFont.load_default()
        print("Fonte não encontrada, usando padrão")

    text = "BEM VINDO"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    text_x = (base_img.width - text_w) // 2
    text_y = y + 270

    # Sombra leve para destacar
    shadow_offset = 4
    draw.text((text_x + shadow_offset, text_y + shadow_offset), text, font=font, fill="black")

    # Texto principal em branco
    draw.text((text_x, text_y), text, font=font, fill="white")

    # Salvar resultado em PNG
    output = BytesIO()
    base_img.save(output, format="PNG")
    output.seek(0)

    return send_file(output, mimetype="image/png")

if __name__ == "__main__":
    app.run(debug=True)

