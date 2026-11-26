from database import SessionLocal, engine, Base
from models import Food

# Approximate values per serving. Rough estimates for learning purposes only.
FOODS = [
    {"name": "Roti", "serving": "1 medium (40 g)", "calories": 104, "protein_g": 3.1, "carbs_g": 18, "fat_g": 2.5},
    {"name": "Cooked rice", "serving": "1 cup (158 g)", "calories": 205, "protein_g": 4.3, "carbs_g": 45, "fat_g": 0.4},
    {"name": "Dal (cooked)", "serving": "1 cup (200 g)", "calories": 230, "protein_g": 18, "carbs_g": 40, "fat_g": 0.8},
    {"name": "Idli", "serving": "2 pieces (100 g)", "calories": 130, "protein_g": 4, "carbs_g": 27, "fat_g": 0.5},
    {"name": "Plain dosa", "serving": "1 medium (80 g)", "calories": 120, "protein_g": 3, "carbs_g": 20, "fat_g": 3},
    {"name": "Paneer", "serving": "100 g", "calories": 265, "protein_g": 18, "carbs_g": 1.2, "fat_g": 21},
    {"name": "Chicken curry", "serving": "1 cup (200 g)", "calories": 290, "protein_g": 24, "carbs_g": 8, "fat_g": 18},
    {"name": "Boiled egg", "serving": "1 large (50 g)", "calories": 78, "protein_g": 6.3, "carbs_g": 0.6, "fat_g": 5.3},
    {"name": "Curd (plain)", "serving": "1 cup (245 g)", "calories": 150, "protein_g": 8.5, "carbs_g": 11, "fat_g": 8},
    {"name": "Banana", "serving": "1 medium (118 g)", "calories": 105, "protein_g": 1.3, "carbs_g": 27, "fat_g": 0.4},
    {"name": "Apple", "serving": "1 medium (182 g)", "calories": 95, "protein_g": 0.5, "carbs_g": 25, "fat_g": 0.3},
    {"name": "Chapati with ghee", "serving": "1 medium (45 g)", "calories": 130, "protein_g": 3.3, "carbs_g": 18, "fat_g": 5},
    {"name": "Sambar", "serving": "1 cup (200 g)", "calories": 120, "protein_g": 6, "carbs_g": 18, "fat_g": 3},
    {"name": "Upma", "serving": "1 cup (150 g)", "calories": 220, "protein_g": 5, "carbs_g": 35, "fat_g": 7},
    {"name": "Peanuts (roasted)", "serving": "30 g", "calories": 170, "protein_g": 7.5, "carbs_g": 5, "fat_g": 14},
]

Base.metadata.create_all(bind=engine)

db = SessionLocal()
for item in FOODS:
    if not db.query(Food).filter_by(name=item["name"]).first():
        db.add(Food(**item))
db.commit()
db.close()
print(f"Seeded {len(FOODS)} foods (existing ones skipped).")