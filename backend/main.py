from datetime import date
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import User, Food, FoodLog
from schemas import SignupRequest, FoodLogCreate, Token
from nutrition import estimate_targets
from auth import hash_password, verify_password, create_access_token, get_current_user

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Diet Plan API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://smart-diet-frontend-bokkavivek.vercel.app"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def targets_for(user: User) -> dict:
    return estimate_targets(
        user.age, user.sex, user.height_cm,
        user.weight_kg, user.activity, user.goal,
    )


@app.post("/auth/signup", response_model=Token)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    fields = data.model_dump(exclude={"password"})
    user = User(**fields, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return Token(access_token=create_access_token(user.id))


@app.post("/auth/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # The form's "username" field carries the email address.
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.id))


@app.get("/me")
def read_me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "targets": targets_for(user)}


@app.get("/foods")
def list_foods(db: Session = Depends(get_db)):
    return db.query(Food).all()


@app.post("/logs")
def log_food(
    data: FoodLogCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.get(Food, data.food_id):
        raise HTTPException(status_code=404, detail="Food not found")
    entry = FoodLog(user_id=user.id, **data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "message": "Logged"}


@app.get("/summary/{log_date}")
def daily_summary(
    log_date: date,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(FoodLog, Food)
        .join(Food, FoodLog.food_id == Food.id)
        .filter(FoodLog.user_id == user.id, FoodLog.log_date == log_date)
        .all()
    )

    totals = {"calories": 0.0, "protein_g": 0.0, "carbs_g": 0.0, "fat_g": 0.0}
    for log, food in logs:
        totals["calories"] += food.calories * log.servings
        totals["protein_g"] += food.protein_g * log.servings
        totals["carbs_g"] += food.carbs_g * log.servings
        totals["fat_g"] += food.fat_g * log.servings

    targets = targets_for(user)
    return {
        "date": str(log_date),
        "consumed": {k: round(v, 1) for k, v in totals.items()},
        "targets": {
            "calories": targets["estimated_calories"],
            "protein_g": targets["protein_g"],
            "carbs_g": targets["carbs_g"],
            "fat_g": targets["fat_g"],
        },
        "note": targets["note"],
    }

@app.get("/logs/{log_date}")
def logs_for_day(
    log_date: date,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(FoodLog, Food)
        .join(Food, FoodLog.food_id == Food.id)
        .filter(FoodLog.user_id == user.id, FoodLog.log_date == log_date)
        .all()
    )
    meals = {"breakfast": [], "lunch": [], "dinner": [], "snack": []}
    for log, food in rows:
        meals[log.meal].append({
            "id": log.id,
            "name": food.name,
            "servings": log.servings,
            "calories": round(food.calories * log.servings, 1),
        })
    return meals

    # Serve the frontend files. This must stay LAST, after all the API routes.
frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")