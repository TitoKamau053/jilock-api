# src/api/verification.py
from fastapi import APIRouter, HTTPException, Depends
from config.supabase_config import supabase
from src.schemas.request_models import VerificationRequest
from src.services.ai_service import verify_proof_via_ai
from src.api.auth import verify_supabase_token
from datetime import datetime, timezone

router = APIRouter(prefix="/api/verify", tags=["Verification"])


@router.post("/process")
async def process_verification(
        payload: VerificationRequest,
        uid: str = Depends(verify_supabase_token)
):
    if uid != payload.uid:
        raise HTTPException(status_code=403, detail="Not authorized.")

    obj_res = supabase.table("objectives").select("*").eq("id", payload.objective_id).execute()
    if not obj_res.data:
        raise HTTPException(status_code=404, detail="Objective tracking record missing.")

    objective_data = obj_res.data[0]

    # Guard against double verification
    if objective_data.get("status") == "Completed":
        raise HTTPException(status_code=400, detail="Objective has already been verified and completed.")

    ai_result = verify_proof_via_ai(
        image_url=str(payload.image_url),
        objective_title=objective_data.get("title", ""),
        category=payload.category
    )

    if not ai_result.get("is_verified"):
        return {"status": "rejected", "reason": ai_result.get("reasoning")}

    xp_matrix = {"Daily": 10, "Weekly": 50, "Monthly": 200}
    xp_to_award = xp_matrix.get(payload.duration_type, 10)
    now = datetime.now(timezone.utc).isoformat()

    # 1. Update Objective
    supabase.table("objectives").update({
        "status": "Completed",
        "ai_reasoning": ai_result.get("reasoning"),
        "verified_at": now,
        "last_modified": now
    }).eq("id", payload.objective_id).execute()

    # 2. Fetch User & Update XP + Streak
    user_res = supabase.table("users").select("total_xp, current_streaks").eq("uid", uid).execute()

    current_xp = 0
    streaks = {}
    if user_res.data:
        current_xp = user_res.data[0].get("total_xp", 0)
        streaks = user_res.data[0].get("current_streaks") or {}

    # Increment streak for this category
    streaks[payload.category] = streaks.get(payload.category, 0) + 1

    supabase.table("users").update({
        "total_xp": current_xp + xp_to_award,
        "current_streaks": streaks,
        "last_modified": now
    }).eq("uid", uid).execute()

    return {
        "status": "approved",
        "xp_awarded": xp_to_award,
        "new_streak": streaks[payload.category],
        "reasoning": ai_result.get("reasoning")
    }