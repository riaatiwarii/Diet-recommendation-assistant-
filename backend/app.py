from __future__ import annotations

from fastapi import FastAPI

from .database import init_db, list_recent_recommendations, save_recommendation
from .models import DietRecommendation, UserProfile
from .nutrition_rules import (
    bmi_category,
    build_daily_plan,
    build_rule_guidance,
    build_weekly_plan,
    calculate_bmi,
    recommendations_for,
    restrictions_for,
)
from .ollama_client import generate_guidance_with_ollama


app = FastAPI(
    title="Diet Recommendation Assistant API",
    description="Personalized diet plan generator with condition-based rules and Ollama guidance.",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/recommend", response_model=DietRecommendation)
def recommend(profile: UserProfile) -> DietRecommendation:
    bmi = calculate_bmi(profile.height_cm, profile.weight_kg)
    category = bmi_category(bmi)
    restricted_foods = restrictions_for(profile.conditions, profile.allergies, profile.disliked_foods)
    recommended_foods = recommendations_for(profile.conditions)
    daily_plan = build_daily_plan(profile)
    weekly_plan = build_weekly_plan(profile)

    guidance, ai_used = generate_guidance_with_ollama(
        profile=profile,
        bmi=bmi,
        bmi_category=category,
        restricted_foods=restricted_foods,
        recommended_foods=recommended_foods,
    )
    if not guidance:
        guidance = build_rule_guidance(profile, bmi, category, restricted_foods)

    recommendation = DietRecommendation(
        profile=profile,
        bmi=bmi,
        bmi_category=category,
        daily_plan=daily_plan,
        weekly_plan=weekly_plan,
        restricted_foods=restricted_foods,
        recommended_foods=recommended_foods,
        guidance=guidance,
        ai_used=ai_used,
    )
    save_recommendation(recommendation)
    return recommendation


@app.get("/history")
def history(limit: int = 10) -> list[dict]:
    return list_recent_recommendations(limit=limit)

