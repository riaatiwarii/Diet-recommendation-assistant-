# Diet Recommendation Assistant

An AI-powered diet planning system for users managing conditions such as diabetes, hypertension, obesity, cholesterol imbalance, and digestive disorders.

The project uses:

- FastAPI backend for recommendation APIs and history storage
- Streamlit frontend for the dashboard experience
- SQLite database by default
- Ollama local model integration for AI-generated nutrition guidance
- Rule-based safety layer for condition-specific food restrictions

> This is an educational assistant, not a medical diagnosis tool. Users should consult a registered dietitian or doctor before making major diet changes.

## Project Structure

```text
backend/
  app.py              FastAPI application
  database.py         SQLite setup and history storage
  models.py           Pydantic request/response models
  nutrition_rules.py  Condition-based rules and meal planner
  ollama_client.py    Local Ollama integration
frontend/
  streamlit_app.py    Streamlit dashboard
data/
  diet_assistant.db   Created automatically
tests/
  test_rules.py       Basic rule tests
```

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Optional: install and run Ollama, then pull a model:

```powershell
ollama pull llama3.1
ollama serve
```

If Ollama is not running, the app still works using the rule-based planner.

## Run The Backend

```powershell
uvicorn backend.app:app --reload
```

On Windows you can also run:

```powershell
.\start_backend.bat
```

API docs will be available at:

```text
http://127.0.0.1:8000/docs
```

## Run The Frontend

Open a second terminal:

```powershell
streamlit run frontend/streamlit_app.py
```

On Windows you can also run:

```powershell
.\start_frontend.bat
```

## Main Features

- Health input collection
- Condition-based diet planning
- Breakfast, lunch, dinner, and snack suggestions
- Weekly meal plan generation
- Nutritional breakdown with calories, protein, carbs, and fats
- Food restriction alerts by medical condition
- Recommendation history saved in SQLite
- Dashboard charts for daily nutrition totals
