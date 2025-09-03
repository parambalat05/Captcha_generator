import random
import string
import sqlite3
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# -----------------------------
# Database Setup
# -----------------------------
conn = sqlite3.connect("captcha.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS captcha_store (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    captcha_text TEXT NOT NULL,
    filename TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    used INTEGER DEFAULT 0
)
""")
conn.commit()

# -----------------------------
# Function to Generate CAPTCHA Text
# -----------------------------
def generate_captcha_text(length=6):
    chars = string.ascii_letters + string.digits   # A-Z, a-z, 0-9
    return ''.join(random.choices(chars, k=length))

# -----------------------------
# Function to Generate CAPTCHA Image (Stronger Blur)
# -----------------------------
def generate_captcha():
    captcha_text = generate_captcha_text()

    # Create base image
    width, height = 240, 100
    image = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)

    # Fonts
    fonts = ["arial.ttf", "times.ttf", "calibri.ttf", "comic.ttf", "cour.ttf"]
    font_path = random.choice(fonts)
    try:
        font = ImageFont.truetype(font_path, 50)
    except:
        font = ImageFont.load_default()

    # Draw text
    text_width, text_height = draw.textbbox((0, 0), captcha_text, font=font)[2:]
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    draw.text((x, y), captcha_text, font=font,
              fill=(random.randint(0, 120),
                    random.randint(0, 120),
                    random.randint(0, 120)))

    # Noise - lines
    for _ in range(8):
        draw.line([(random.randint(0, width), random.randint(0, height)),
                   (random.randint(0, width), random.randint(0, height))],
                  fill=(random.randint(0, 255), random.randint(0, 255),
                        random.randint(0, 255)), width=2)

    # Noise - dots
    for _ in range(150):
        draw.point((random.randint(0, width), random.randint(0, height)),
                   fill=(random.randint(0, 255), random.randint(0, 255),
                         random.randint(0, 255)))

    # Apply stronger blur
    image = image.filter(ImageFilter.GaussianBlur(2.5))   # increase blur radius
    image = image.filter(ImageFilter.SMOOTH_MORE)         # extra smoothing

    # Save file
    filename = f"captcha_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    image.save(filename)

    try:
        image.show()
    except:
        pass

    # Save to DB
    created_at = datetime.now()
    cursor.execute(
        "INSERT INTO captcha_store (captcha_text, filename, created_at) VALUES (?, ?, ?)",
        (captcha_text, filename, created_at))
    conn.commit()

    print(f"✅ CAPTCHA saved: {filename}")
    return captcha_text, created_at

# -----------------------------
# Verify CAPTCHA with Expiration
# -----------------------------
def verify_captcha(correct_text, created_at):
    expiration_time = created_at + timedelta(minutes=5)
    user_input = input("Enter CAPTCHA: ")

    if datetime.now() > expiration_time:
        print("⏳ CAPTCHA expired! Please try again.")
        return False

    if user_input == correct_text:
        print("✅ Correct!")
        return True
    else:
        print("❌ Wrong, try again.")
        return False

# -----------------------------
# Main Program
# -----------------------------
if __name__ == "__main__":
    while True:
        captcha_text, created_at = generate_captcha()
        if verify_captcha(captcha_text, created_at):
            break
