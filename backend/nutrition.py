ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
}

GOAL_ADJUSTMENTS = {
    "loss": -500,
    "maintenance": 0,
    "gain": 300,
}


def estimate_targets(age: int, sex: str, height_cm: float,
                     weight_kg: float, activity: str, goal: str) -> dict:
    """Estimate daily calorie and macro targets. These are rough estimates,
    not medical advice."""
    if sex == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    tdee = bmr * ACTIVITY_MULTIPLIERS[activity]
    calories = round(tdee + GOAL_ADJUSTMENTS[goal])

    protein_g = round(weight_kg * (1.8 if goal == "gain" else 1.6))
    fat_g = round(calories * 0.25 / 9)
    carbs_g = round((calories - protein_g * 4 - fat_g * 9) / 4)

    return {
        "estimated_calories": calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g,
        "note": "Estimate only. Not a substitute for a doctor or dietitian.",
    }