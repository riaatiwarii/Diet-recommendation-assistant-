from __future__ import annotations

from copy import deepcopy
from typing import Dict, Iterable, List

from .models import DailyPlan, DietPreference, HealthCondition, Meal, UserProfile


DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

CONDITION_RESTRICTIONS: Dict[HealthCondition, List[str]] = {
    HealthCondition.diabetes: [
        "Sugary drinks",
        "Sweets and desserts",
        "White bread",
        "Large portions of white rice",
        "Fruit juices",
    ],
    HealthCondition.hypertension: [
        "High-salt packaged snacks",
        "Pickles",
        "Processed meats",
        "Instant noodles",
        "Excess salt",
    ],
    HealthCondition.obesity: [
        "Deep-fried foods",
        "Sugary beverages",
        "Fast food",
        "Large dessert portions",
        "Refined flour snacks",
    ],
    HealthCondition.high_cholesterol: [
        "Butter-heavy foods",
        "Cream-based dishes",
        "Processed meats",
        "Deep-fried snacks",
        "Trans-fat bakery items",
    ],
    HealthCondition.digestive_disorder: [
        "Very spicy foods",
        "Carbonated drinks",
        "Heavy fried meals",
        "Excess caffeine",
        "Large late-night meals",
    ],
}

CONDITION_RECOMMENDATIONS: Dict[HealthCondition, List[str]] = {
    HealthCondition.diabetes: ["Oats", "Millets", "Lentils", "Leafy greens", "Nuts in small portions"],
    HealthCondition.hypertension: ["Banana", "Low-fat curd", "Leafy greens", "Lentils", "Unsalted nuts"],
    HealthCondition.obesity: ["Vegetable soups", "Lean proteins", "Salads", "Whole grains", "Low-fat curd"],
    HealthCondition.high_cholesterol: ["Oats", "Beans", "Fruits", "Vegetables", "Fatty fish or flax seeds"],
    HealthCondition.digestive_disorder: ["Curd", "Steamed vegetables", "Rice porridge", "Banana", "Ginger tea"],
}

MEAL_LIBRARY: Dict[DietPreference, List[Meal]] = {
    DietPreference.vegetarian: [
        Meal(name="Oats and Fruit Bowl", items=["oats", "low-fat milk", "apple", "chia seeds"], calories=360, protein_g=15, carbs_g=55, fat_g=9, notes="High fiber breakfast with controlled sugar."),
        Meal(name="Moong Dal Khichdi", items=["moong dal", "brown rice", "vegetables", "curd"], calories=520, protein_g=23, carbs_g=78, fat_g=12, notes="Balanced, light, and digestion-friendly."),
        Meal(name="Sprouts Chaat", items=["mixed sprouts", "cucumber", "tomato", "lemon"], calories=220, protein_g=14, carbs_g=30, fat_g=5, notes="Protein-rich snack with low fat."),
        Meal(name="Paneer Millet Plate", items=["grilled paneer", "millet roti", "mixed vegetables"], calories=560, protein_g=31, carbs_g=58, fat_g=22, notes="Good protein and complex carbohydrates."),
    ],
    DietPreference.non_vegetarian: [
        Meal(name="Egg Oats Breakfast", items=["eggs", "oats", "spinach", "tomato"], calories=390, protein_g=24, carbs_g=38, fat_g=16, notes="Protein-forward breakfast."),
        Meal(name="Grilled Chicken Bowl", items=["grilled chicken", "brown rice", "salad", "curd"], calories=560, protein_g=42, carbs_g=55, fat_g=14, notes="Lean protein with whole grains."),
        Meal(name="Fruit and Nuts Snack", items=["guava", "almonds", "curd"], calories=260, protein_g=11, carbs_g=25, fat_g=13, notes="Steady energy snack."),
        Meal(name="Fish Curry Plate", items=["fish curry", "millet roti", "steamed vegetables"], calories=540, protein_g=36, carbs_g=48, fat_g=20, notes="Heart-supportive dinner when cooked with less oil."),
    ],
    DietPreference.vegan: [
        Meal(name="Tofu Scramble", items=["tofu", "spinach", "tomato", "millet toast"], calories=380, protein_g=24, carbs_g=36, fat_g=15, notes="Plant protein breakfast."),
        Meal(name="Chickpea Quinoa Bowl", items=["chickpeas", "quinoa", "salad", "lemon dressing"], calories=540, protein_g=24, carbs_g=72, fat_g=15, notes="High fiber lunch."),
        Meal(name="Roasted Chana Snack", items=["roasted chana", "cucumber", "herbal tea"], calories=210, protein_g=12, carbs_g=28, fat_g=5, notes="Crunchy low-oil snack."),
        Meal(name="Lentil Soup Dinner", items=["lentil soup", "brown rice", "steamed vegetables"], calories=500, protein_g=24, carbs_g=76, fat_g=10, notes="Light dinner with slow carbohydrates."),
    ],
    DietPreference.eggetarian: [
        Meal(name="Vegetable Omelette", items=["eggs", "onion", "tomato", "spinach", "multigrain toast"], calories=380, protein_g=25, carbs_g=34, fat_g=16, notes="Protein-rich and filling."),
        Meal(name="Rajma Brown Rice", items=["rajma", "brown rice", "salad", "curd"], calories=560, protein_g=23, carbs_g=88, fat_g=10, notes="Fiber-rich lunch."),
        Meal(name="Boiled Egg Snack", items=["boiled eggs", "carrot sticks", "green tea"], calories=230, protein_g=16, carbs_g=12, fat_g=13, notes="Simple satiety snack."),
        Meal(name="Vegetable Dalia", items=["dalia", "mixed vegetables", "curd"], calories=460, protein_g=18, carbs_g=70, fat_g=10, notes="Light and steady dinner."),
    ],
}


def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    height_m = height_cm / 100
    return round(weight_kg / (height_m * height_m), 1)


def bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def unique_items(groups: Iterable[Iterable[str]]) -> List[str]:
    seen = set()
    result = []
    for group in groups:
        for item in group:
            key = item.lower()
            if key not in seen:
                seen.add(key)
                result.append(item)
    return result


def restrictions_for(conditions: List[HealthCondition], allergies: str | None, disliked_foods: str | None) -> List[str]:
    active_conditions = [condition for condition in conditions if condition != HealthCondition.none]
    condition_groups = [CONDITION_RESTRICTIONS.get(condition, []) for condition in active_conditions]
    custom = []
    for raw in [allergies or "", disliked_foods or ""]:
        custom.extend([item.strip() for item in raw.split(",") if item.strip()])
    return unique_items([*condition_groups, custom])


def recommendations_for(conditions: List[HealthCondition]) -> List[str]:
    active_conditions = [condition for condition in conditions if condition != HealthCondition.none]
    groups = [CONDITION_RECOMMENDATIONS.get(condition, []) for condition in active_conditions]
    if not groups:
        groups = [["Seasonal fruits", "Vegetables", "Whole grains", "Lean proteins", "Curd or fermented foods"]]
    return unique_items(groups)


def build_daily_plan(profile: UserProfile, day: str = "Monday", offset: int = 0) -> DailyPlan:
    meals = MEAL_LIBRARY[profile.preference]
    rotated = meals[offset % len(meals) :] + meals[: offset % len(meals)]
    breakfast, lunch, snack, dinner = [deepcopy(meal) for meal in rotated[:4]]

    total_calories = sum(meal.calories for meal in [breakfast, lunch, snack, dinner])
    total_protein = round(sum(meal.protein_g for meal in [breakfast, lunch, snack, dinner]), 1)
    total_carbs = round(sum(meal.carbs_g for meal in [breakfast, lunch, snack, dinner]), 1)
    total_fat = round(sum(meal.fat_g for meal in [breakfast, lunch, snack, dinner]), 1)

    return DailyPlan(
        day=day,
        breakfast=breakfast,
        lunch=lunch,
        snack=snack,
        dinner=dinner,
        total_calories=total_calories,
        total_protein_g=total_protein,
        total_carbs_g=total_carbs,
        total_fat_g=total_fat,
    )


def build_weekly_plan(profile: UserProfile) -> List[DailyPlan]:
    return [build_daily_plan(profile, day=day, offset=index) for index, day in enumerate(DAYS)]


def build_rule_guidance(profile: UserProfile, bmi: float, category: str, restricted_foods: List[str]) -> str:
    active_conditions = [condition for condition in profile.conditions if condition != HealthCondition.none]
    conditions = ", ".join(active_conditions) if active_conditions else "general wellness"
    calorie_text = f" Aim near {profile.target_calories} calories per day." if profile.target_calories else ""
    return (
        f"{profile.name}, your BMI is {bmi} ({category}). This plan focuses on {profile.goal.lower()} "
        f"while considering {conditions.lower()}.{calorie_text} Prefer home-cooked meals, keep portions consistent, "
        f"drink enough water, and avoid: {', '.join(restricted_foods[:6])}."
    )
