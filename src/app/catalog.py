EXERCISES = [
    {"id": "EX-001", "name": "Running", "calories_per_minute": 10},
    {"id": "EX-002", "name": "Swimming", "calories_per_minute": 8},
    {"id": "EX-003", "name": "Cycling", "calories_per_minute": 7},
    {"id": "EX-004", "name": "Jumping Jacks", "calories_per_minute": 8},
    {"id": "EX-005", "name": "Push-ups", "calories_per_minute": 7},
    {"id": "EX-006", "name": "Squats", "calories_per_minute": 6},
    {"id": "EX-007", "name": "Pull-ups", "calories_per_minute": 8},
    {"id": "EX-008", "name": "Walking", "calories_per_minute": 4},
    {"id": "EX-009", "name": "Yoga", "calories_per_minute": 3},
    {"id": "EX-010", "name": "Plank", "calories_per_minute": 4},
]


def exercise_by_id(exercise_id):
    for exercise in EXERCISES:
        if exercise["id"] == exercise_id:
            return dict(exercise)
    return None


def calories_burned(exercise, duration_minutes):
    return exercise["calories_per_minute"] * duration_minutes
