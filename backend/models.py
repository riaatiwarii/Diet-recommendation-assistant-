from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class HealthCondition(str, Enum):
    diabetes = "Diabetes"
    hypertension = "Hypertension"
    obesity = "Obesity"
    high_cholesterol = "High Cholesterol"
    digestive_disorder = "Digestive Disorder"
    none = "None"


class DietPreference(str, Enum):
    vegetarian = "Vegetarian"
    non_vegetarian = "Non-Vegetarian"
    vegan = "Vegan"
    eggetarian = "Eggetarian"


class Goal(str, Enum):
    weight_loss = "Weight Loss"
    weight_maintenance = "Weight Maintenance"
    muscle_gain = "Muscle Gain"
    blood_sugar_control = "Blood Sugar Control"
    heart_health = "Heart Health"
    digestion_support = "Digestion Support"


class UserProfile(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    age: int = Field(ge=12, le=100)
    gender: str = Field(default="Prefer not to say", max_length=40)
    height_cm: float = Field(gt=80, lt=250)
    weight_kg: float = Field(gt=25, lt=250)
    activity_level: str = Field(default="Moderate")
    conditions: List[HealthCondition] = Field(default_factory=list)
    preference: DietPreference
    goal: Goal
    allergies: Optional[str] = ""
    disliked_foods: Optional[str] = ""
    target_calories: Optional[int] = Field(default=None, ge=1000, le=4500)


class Meal(BaseModel):
    name: str
    items: List[str]
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
    notes: str


class DailyPlan(BaseModel):
    day: str
    breakfast: Meal
    lunch: Meal
    snack: Meal
    dinner: Meal
    total_calories: int
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float


class DietRecommendation(BaseModel):
    profile: UserProfile
    bmi: float
    bmi_category: str
    daily_plan: DailyPlan
    weekly_plan: List[DailyPlan]
    restricted_foods: List[str]
    recommended_foods: List[str]
    guidance: str
    ai_used: bool

