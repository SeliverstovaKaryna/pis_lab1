def public_user(user):
    return {
        "id": user["id"],
        "login": user["login"],
        "created_at": user["created_at"],
        "updated_at": user["updated_at"],
    }


def public_entry(entry):
    return {
        "id": entry["id"],
        "exercise": entry["exercise"],
        "duration_minutes": entry["duration_minutes"],
        "calories_burned": entry["calories_burned"],
        "performed_date": entry["performed_date"],
        "notes": entry["notes"],
        "created_at": entry["created_at"],
        "updated_at": entry["updated_at"],
    }
