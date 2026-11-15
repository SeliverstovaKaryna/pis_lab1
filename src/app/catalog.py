EXERCISES = [
    {"id": "EX-001", "name": "Running"},
    {"id": "EX-002", "name": "Swimming"},
    {"id": "EX-003", "name": "Cycling"},
    {"id": "EX-004", "name": "Jumping Jacks"},
    {"id": "EX-005", "name": "Push-ups"},
    {"id": "EX-006", "name": "Squats"},
    {"id": "EX-007", "name": "Pull-ups"},
    {"id": "EX-008", "name": "Walking"},
    {"id": "EX-009", "name": "Yoga"},
    {"id": "EX-010", "name": "Plank"},
]


def exercise_by_id(exercise_id):
    for exercise in EXERCISES:
        if exercise["id"] == exercise_id:
            return dict(exercise)
    return None
