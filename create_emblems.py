from PIL import Image, ImageDraw, ImageFont
import os


def create_emblems():
    """Создает эмблемы для кают"""
    emblem_path = 'static/images/emblems'
    os.makedirs(emblem_path, exist_ok=True)

    # Эмблема для молодых (до 21 года)
    img_young = Image.new('RGB', (200, 200), color=(100, 200, 255))  # Голубой
    draw = ImageDraw.Draw(img_young)
    draw.ellipse([20, 20, 180, 180], outline=(255, 255, 255), width=5)
    draw.text((100, 100), "YOUNG", fill=(255, 255, 255), anchor="mm")
    img_young.save(f'{emblem_path}/young.png')
    print(f"Создана эмблема: {emblem_path}/young.png")

    # Эмблема для взрослых (21+)
    img_adult = Image.new('RGB', (200, 200), color=(255, 100, 100))  # Красный
    draw = ImageDraw.Draw(img_adult)
    draw.rectangle([20, 20, 180, 180], outline=(255, 255, 255), width=5)
    draw.text((100, 100), "ADULT", fill=(255, 255, 255), anchor="mm")
    img_adult.save(f'{emblem_path}/adult.png')
    print(f"Создана эмблема: {emblem_path}/adult.png")


if __name__ == "__main__":
    create_emblems()
    print("Эмблемы созданы!")