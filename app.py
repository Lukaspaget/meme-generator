import base64
import io
import os
import socket

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps

app = Flask(__name__)

# Pisavi se namestita v Dockerfile (fonts-dejavu-core, fonts-noto-color-emoji)
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EMOJI_FONT_PATH = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def get_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default(size=size)


def is_emoji(ch):
    code = ord(ch)
    return code >= 0x1F000 or 0x2600 <= code <= 0x27BF or 0x2B00 <= code <= 0x2BFF


def emoji_image(ch, size):
    """Narise en emoji (barvna pisava deluje samo v velikosti 109) in ga pomanjsa."""
    font = ImageFont.truetype(EMOJI_FONT_PATH, 109)
    img = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((0, 0), ch, font=font, embedded_color=True)
    img = img.crop(img.getbbox())
    return img.resize((size, size))


def text_width(draw, text, font):
    """Sirina vrstice - emoji steje kot kvadrat velikosti pisave."""
    width = 0
    for ch in text:
        if ch in "️‍":
            continue
        width += font.size if is_emoji(ch) else draw.textlength(ch, font=font)
    return width


def draw_line(img, draw, x, y, line, font, stroke):
    """Narise vrstico znak za znakom: navaden tekst s pisavo, emoji kot slika."""
    for ch in line:
        if ch in "️‍":
            continue
        if is_emoji(ch) and os.path.exists(EMOJI_FONT_PATH):
            emoji = emoji_image(ch, font.size)
            img.paste(emoji, (int(x), int(y + font.size * 0.1)), emoji)
            x += font.size
        else:
            draw.text((x, y), ch, font=font, fill="white",
                      stroke_width=stroke, stroke_fill="black")
            x += draw.textlength(ch, font=font)


def wrap_text(draw, text, font, max_width):
    """Razbije tekst v vrstice, da ne gre cez rob slike."""
    lines, line = [], ""
    for word in text.upper().split():
        test = (line + " " + word).strip()
        if text_width(draw, test, font) <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def make_meme(img, top_text, bottom_text):
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((1000, 1000))
    width, height = img.size
    draw = ImageDraw.Draw(img)

    size = max(20, width // 10)
    font = get_font(size)
    stroke = max(2, size // 15)
    line_height = int(size * 1.2)
    margin = int(height * 0.03)

    def draw_lines(lines, y):
        for line in lines:
            line_width = text_width(draw, line, font)
            draw_line(img, draw, (width - line_width) / 2, y, line, font, stroke)
            y += line_height

    top_lines = wrap_text(draw, top_text, font, width * 0.9)
    bottom_lines = wrap_text(draw, bottom_text, font, width * 0.9)

    draw_lines(top_lines, margin)
    draw_lines(bottom_lines, height - margin - line_height * len(bottom_lines))
    return img


@app.route("/", methods=["GET", "POST"])
def index():
    meme, error = None, None

    if request.method == "POST":
        file = request.files.get("image")
        if not file or file.filename == "":
            error = "Najprej izberi sliko."
        else:
            try:
                # 1. prejem datoteke  2. obdelava  3. vrnitev slike
                img = Image.open(file.stream)
                result = make_meme(img, request.form.get("top", ""),
                                   request.form.get("bottom", ""))
                buffer = io.BytesIO()
                result.save(buffer, format="JPEG", quality=90)
                meme = base64.b64encode(buffer.getvalue()).decode()
            except Exception:
                error = "Datoteka ni veljavna slika."

    return render_template(
        "index.html",
        meme=meme,
        error=error,
        in_docker=os.path.exists("/.dockerenv"),
        container_id=socket.gethostname(),
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
