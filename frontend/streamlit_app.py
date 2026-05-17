from __future__ import annotations

import pandas as pd
import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


st.set_page_config(page_title="Diet Recommendation Assistant", layout="wide")

st.title("Diet Recommendation Assistant")
st.caption("Personalized meal planning for health conditions, preferences, and nutrition goals.")
st.caption("Educational support only. Consult a qualified clinician for medical diet decisions.")


def api_post(path: str, payload: dict) -> dict:
    response = requests.post(f"{API_URL}{path}", json=payload, timeout=40)
    response.raise_for_status()
    return response.json()


def render_meal(title: str, meal: dict) -> None:
    with st.container(border=True):
        st.subheader(title)
        st.markdown(f"**{meal['name']}**")
        st.write(", ".join(meal["items"]))
        st.caption(meal["notes"])
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Calories", meal["calories"])
        c2.metric("Protein", f"{meal['protein_g']} g")
        c3.metric("Carbs", f"{meal['carbs_g']} g")
        c4.metric("Fat", f"{meal['fat_g']} g")


with st.sidebar:
    st.header("Health Input")
    name = st.text_input("Name", value="Sample User")
    age = st.number_input("Age", min_value=12, max_value=100, value=28)
    gender = st.selectbox("Gender", ["Prefer not to say", "Female", "Male", "Other"])
    height_cm = st.number_input("Height (cm)", min_value=100.0, max_value=230.0, value=165.0)
    weight_kg = st.number_input("Weight (kg)", min_value=30.0, max_value=220.0, value=70.0)
    activity_level = st.selectbox("Activity Level", ["Low", "Moderate", "High"])
    conditions = st.multiselect(
        "Medical Conditions",
        ["Diabetes", "Hypertension", "Obesity", "High Cholesterol", "Digestive Disorder", "None"],
        default=["None"],
    )
    preference = st.selectbox("Diet Preference", ["Vegetarian", "Non-Vegetarian", "Vegan", "Eggetarian"])
    goal = st.selectbox(
        "Goal",
        [
            "Weight Loss",
            "Weight Maintenance",
            "Muscle Gain",
            "Blood Sugar Control",
            "Heart Health",
            "Digestion Support",
        ],
    )
    allergies = st.text_input("Allergies", placeholder="peanuts, milk")
    disliked_foods = st.text_input("Foods to Avoid", placeholder="brinjal, mushrooms")
    target_calories_enabled = st.checkbox("Set target calories")
    target_calories = None
    if target_calories_enabled:
        target_calories = st.number_input("Target Calories", min_value=1000, max_value=4500, value=1800)

    submitted = st.button("Generate Diet Plan", type="primary", use_container_width=True)


if submitted:
    selected_conditions = [] if "None" in conditions else conditions
    payload = {
        "name": name,
        "age": age,
        "gender": gender,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
        "activity_level": activity_level,
        "conditions": selected_conditions,
        "preference": preference,
        "goal": goal,
        "allergies": allergies,
        "disliked_foods": disliked_foods,
        "target_calories": target_calories,
    }

    try:
        st.session_state["recommendation"] = api_post("/recommend", payload)
    except requests.RequestException as exc:
        st.error(f"Could not reach backend at {API_URL}. Start it with: uvicorn backend.app:app --reload")
        st.exception(exc)


recommendation = st.session_state.get("recommendation")

if not recommendation:
    st.info("Fill the health input form and generate a personalized plan.")
else:
    st.header(f"Plan for {recommendation['profile']['name']}")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("BMI", recommendation["bmi"])
    k2.metric("BMI Category", recommendation["bmi_category"])
    k3.metric("AI Guidance", "Ollama" if recommendation["ai_used"] else "Rule-based")
    k4.metric("Daily Calories", recommendation["daily_plan"]["total_calories"])

    st.subheader("Guidance")
    st.write(recommendation["guidance"])

    tab_daily, tab_weekly, tab_nutrition, tab_restrictions = st.tabs(
        ["Daily Meals", "Weekly Plan", "Nutrition Dashboard", "Restrictions"]
    )

    with tab_daily:
        daily = recommendation["daily_plan"]
        c1, c2 = st.columns(2)
        with c1:
            render_meal("Breakfast", daily["breakfast"])
            render_meal("Snack", daily["snack"])
        with c2:
            render_meal("Lunch", daily["lunch"])
            render_meal("Dinner", daily["dinner"])

    with tab_weekly:
        rows = []
        for day in recommendation["weekly_plan"]:
            rows.append(
                {
                    "Day": day["day"],
                    "Breakfast": day["breakfast"]["name"],
                    "Lunch": day["lunch"]["name"],
                    "Snack": day["snack"]["name"],
                    "Dinner": day["dinner"]["name"],
                    "Calories": day["total_calories"],
                    "Protein (g)": day["total_protein_g"],
                    "Carbs (g)": day["total_carbs_g"],
                    "Fat (g)": day["total_fat_g"],
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tab_nutrition:
        daily = recommendation["daily_plan"]
        nutrition_df = pd.DataFrame(
            [
                {"Nutrient": "Protein", "Grams": daily["total_protein_g"]},
                {"Nutrient": "Carbs", "Grams": daily["total_carbs_g"]},
                {"Nutrient": "Fat", "Grams": daily["total_fat_g"]},
            ]
        )
        st.bar_chart(nutrition_df, x="Nutrient", y="Grams")

        weekly_df = pd.DataFrame(
            [
                {"Day": day["day"], "Calories": day["total_calories"]}
                for day in recommendation["weekly_plan"]
            ]
        )
        st.line_chart(weekly_df, x="Day", y="Calories")

    with tab_restrictions:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Avoid / Limit")
            for food in recommendation["restricted_foods"]:
                st.warning(food)
        with c2:
            st.subheader("Recommended")
            for food in recommendation["recommended_foods"]:
                st.success(food)
