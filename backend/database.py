from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from .models import DietRecommendation, UserProfile


DB_PATH = Path(__file__).resolve().parents[1] / "data" / "diet_assistant.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                conditions TEXT NOT NULL,
                goal TEXT NOT NULL,
                created_at TEXT NOT NULL,
                payload TEXT NOT NULL
            )
            """
        )


def save_recommendation(recommendation: DietRecommendation) -> int:
    init_db()
    profile: UserProfile = recommendation.profile
    payload = recommendation.model_dump_json()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO recommendations (user_name, conditions, goal, created_at, payload)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                profile.name,
                ", ".join(profile.conditions),
                profile.goal,
                datetime.utcnow().isoformat(timespec="seconds"),
                payload,
            ),
        )
        return int(cursor.lastrowid)


def list_recent_recommendations(limit: int = 10) -> list[dict]:
    init_db()
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, user_name, conditions, goal, created_at, payload
            FROM recommendations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        result.append(item)
    return result

