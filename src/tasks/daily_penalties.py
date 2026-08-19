import sys
import os
from datetime import datetime, timezone

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config.supabase_config import supabase
from src.services.notification import send_push_notification

PENALTY_MATRIX = {"Daily": 5, "Weekly": 20, "Monthly": 50}


def process_expired_objectives():
    now = datetime.now(timezone.utc).isoformat()
    print(f"[{now}] Starting daily penalty sweep...")

    # Fetch expired objectives
    expired_res = supabase.table("objectives").select("*") \
        .eq("status", "Pending").lt("due_date", now).execute()

    processed_count = 0
    for obj_data in expired_res.data:
        uid = obj_data.get("uid")
        obj_id = obj_data.get("id")
        category = obj_data.get("category")
        duration = obj_data.get("duration_type", "Daily")
        penalty = PENALTY_MATRIX.get(duration, 5)

        # Mark as Failed
        supabase.table("objectives").update({
            "status": "Failed",
            "last_modified": now
        }).eq("id", obj_id).execute()

        # Update User
        user_res = supabase.table("users").select("total_xp, current_streaks").eq("uid", uid).execute()
        if user_res.data:
            user_data = user_res.data[0]
            new_xp = max(0, user_data.get("total_xp", 0) - penalty)

            streaks = user_data.get("current_streaks", {})
            streaks[category] = 0

            supabase.table("users").update({
                "total_xp": new_xp,
                "current_streaks": streaks,
                "last_modified": now
            }).eq("uid", uid).execute()

        send_push_notification(
            uid=uid,
            title="Objective Failed 📉",
            body=f"You missed your {duration} objective. You lost {penalty} XP."
        )
        processed_count += 1

    print(f"[{datetime.now(timezone.utc)}] Sweep complete. Penalized {processed_count} objectives.")


if __name__ == "__main__":
    process_expired_objectives()