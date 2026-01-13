"""
Script to generate the Network Scanner icon.
Creates a cyberpunk-style network/radar icon.
"""

from PIL import Image, ImageDraw
import math
import os

def create_icon():
    """Create a cyberpunk-style network scanner icon."""
    # Create high-res image for quality
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # Background circle (dark blue)
    draw.ellipse([8, 8, size-8, size-8], fill=(10, 14, 39, 255))
    
    # Outer glow ring (cyan)
    for i in range(4):
        offset = 10 + i * 3
        alpha = 200 - i * 40
        draw.ellipse([offset, offset, size-offset, size-offset], 
                     outline=(0, 217, 255, alpha), width=3)
    
    # Radar circles
    for r in [25, 55, 85]:
        draw.ellipse([center-r, center-r, center+r, center+r],
                     outline=(0, 255, 65, 120), width=2)
    
    # Radar sweep lines
    for angle in [0, 45, 90, 135]:
        rad = math.radians(angle)
        x1 = center + int(90 * math.cos(rad))
        y1 = center + int(90 * math.sin(rad))
        x2 = center - int(90 * math.cos(rad))
        y2 = center - int(90 * math.sin(rad))
        draw.line([(x1, y1), (x2, y2)], fill=(0, 255, 65, 100), width=2)
    
    # Center dot (bright green)
    draw.ellipse([center-10, center-10, center+10, center+10], 
                 fill=(0, 255, 65, 255))
    draw.ellipse([center-6, center-6, center+6, center+6], 
                 fill=(0, 200, 50, 255))
    
    # Network nodes (small dots) - simulating discovered hosts
    nodes = [
        (center + 45, center - 35),
        (center - 55, center + 25),
        (center + 25, center + 60),
        (center - 40, center - 50),
        (center + 65, center + 45),
        (center - 70, center - 15),
    ]
    
    for x, y in nodes:
        # Glow effect
        draw.ellipse([x-10, y-10, x+10, y+10], fill=(0, 255, 65, 60))
        draw.ellipse([x-6, y-6, x+6, y+6], fill=(0, 255, 65, 150))
        draw.ellipse([x-4, y-4, x+4, y+4], fill=(0, 255, 65, 255))
        
        # Connection line to center
        draw.line([(center, center), (x, y)], fill=(0, 217, 255, 120), width=2)
    
    # Scanning arc (bright cyan) - simulating active scan
    draw.arc([center-80, center-80, center+80, center+80],
             -70, 40, fill=(0, 217, 255, 255), width=4)
    
    # Add a second smaller arc
    draw.arc([center-70, center-70, center+70, center+70],
             -60, 30, fill=(0, 255, 255, 200), width=3)
    
    # Save as ICO with multiple sizes
    assets_dir = os.path.dirname(os.path.abspath(__file__))
    icon_path = os.path.join(assets_dir, 'icon.ico')
    
    # Create multiple sizes for ICO
    sizes_list = [16, 24, 32, 48, 64, 128, 256]
    icons = []
    for s in sizes_list:
        resized = img.resize((s, s), Image.Resampling.LANCZOS)
        icons.append(resized)
    
    # Save ICO with all sizes
    img.save(icon_path, format='ICO', sizes=[(s, s) for s in sizes_list])
    
    # Also save PNG for other uses
    png_path = os.path.join(assets_dir, 'icon.png')
    img.save(png_path, format='PNG')
    
    print(f"Icon created successfully at: {icon_path}")
    print(f"PNG version saved at: {png_path}")
    return icon_path

if __name__ == "__main__":
    create_icon()
