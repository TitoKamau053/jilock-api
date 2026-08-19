from fastapi import APIRouter, Depends, HTTPException
from config.supabase_config import supabase
from src.api.auth import verify_supabase_token

router = APIRouter(prefix="/api/gamification", tags=["Gamification"])

@router.get("/leaderboard")
async def get_global_leaderboard(limit: int = 10, uid: str = Depends(verify_supabase_token)):
    try:
        response = supabase.table("users").select("uid, display_name, total_xp") \
            .order("total_xp", desc=True).limit(limit).execute()

        leaderboard = []
        for index, data in enumerate(response.data):
            leaderboard.append({
                "rank": index + 1,
                "uid": data["uid"],
                "display_name": data.get("display_name", "Anonymous User"),
                "total_xp": data.get("total_xp", 0)
            })

        return {"leaderboard": leaderboard}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate leaderboard: {str(e)}")