from datetime import date
from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    name: str
    age: int = Field(gt=0, lt=120)
    sex: str = Field(pattern="^(male|female)$")
    height_cm: float = Field(gt=50, lt=250)
    weight_kg: float = Field(gt=20, lt=300)
    activity: str = Field(pattern="^(sedentary|light|moderate|active)$")
    goal: str = Field(pattern="^(loss|maintenance|gain)$")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class FoodLogCreate(BaseModel):
    food_id: int
    log_date: date
    meal: str = Field(pattern="^(breakfast|lunch|dinner|snack)$")
    servings: float = Field(default=1.0, gt=0, le=10)