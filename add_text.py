from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import os

# Load image
img_path = 'static/assets/images/hero_banner.jpg'
if not os.path.exists(img_path):
    print(f"Error: {img_path} not found.")
    exit(1)
    
img = Image.open(img_path)
# Ensure image is in RGB or RGBA mode
if img.mode != 'RGBA':
    img = img.convert('RGBA')
    
# Create a transparent layer for the text
text_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
draw = ImageDraw.Draw(text_layer)

# Font setup
font_path = "C:\\Windows\\Fonts\\arial.ttf"
try:
    font_size = int(img.height * 0.15)
    font = ImageFont.truetype(font_path, font_size) 
except:
    print("Warning: Arial font not found, using default.")
    font = ImageFont.load_default()

# Text setup
text = "رُوَاء"
reshaped_text = arabic_reshaper.reshape(text)
bidi_text = get_display(reshaped_text)

# Get text size
bbox = draw.textbbox((0, 0), bidi_text, font=font)
text_w = bbox[2] - bbox[0]
text_h = bbox[3] - bbox[1]

# Center coordinates
x = (img.width - text_w) / 2
y = (img.height - text_h) / 2

# Draw shadow
draw.text((x+5, y+5), bidi_text, font=font, fill=(0, 0, 0, 180))
# Draw gold text
draw.text((x, y), bidi_text, font=font, fill=(212, 175, 55, 220)) # Slightly transparent gold

# Composite the text layer onto the original image
final_img = Image.alpha_composite(img, text_layer)
final_img = final_img.convert('RGB') # Convert back to RGB for saving as JPG

# Save
final_img.save(img_path, quality=95)
print("Text added successfully.")
