from backend.models import DietPreference, Goal, HealthCondition, UserProfile
from backend.nutrition_rules import build_weekly_plan, calculate_bmi, restrictions_for


def test_calculate_bmi() -> None:
    assert calculate_bmi(170, 70) == 24.2


def test_diabetes_restrictions_include_sugary_drinks() -> None:
    restricted = restrictions_for([HealthCondition.diabetes], allergies="", disliked_foods="")
    assert "Sugary drinks" in restricted


def test_weekly_plan_has_seven_days() -> None:
    profile = UserProfile(
        name="Test User",
        age=30,
        height_cm=170,
        weight_kg=70,
        conditions=[HealthCondition.hypertension],
        preference=DietPreference.vegetarian,
        goal=Goal.heart_health,
    )
    assert len(build_weekly_plan(profile)) == 7

