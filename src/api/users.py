from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from config.supabase_config import supabase
from src.api.auth import verify_supabase_token
from datetime import datetime, timezone

router = APIRouter(prefix="/api/users", tags=["Users"])


class UserProfileUpsert(BaseModel):
    display_name: Optional[str] = None
    fcm_token: Optional[str] = None
@router.get("/me")
async def get_my_profile(uid: str = Depends(verify_supabase_token)):
    response = supabase.table("users").select("*").eq("uid", uid).execute()

    if not response.data:
        default_data = {
            "uid": uid,
            "display_name": "New User",
            "total_xp": 0,
            "current_streaks": {},
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        supabase.table("users").insert(default_data).execute()
        return default_data

    return response.data[0]
@router.put("/me")
async def update_my_profile(
        payload: UserProfileUpsert,
        uid: str = Depends(verify_supabase_token)
):
    update_data = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not update_data:
        return {"status": "noop"}

    update_data["last_modified"] = datetime.now(timezone.utc).isoformat()
    response = supabase.table("users").update(update_data).eq("uid", uid).execute()

    return response.data[0] if response.data else {"status": "error"}


class PartnerAdd(BaseModel):
    partner_id: str
@router.get("/community")
async def get_all_users(uid: str = Depends(verify_supabase_token)):
    # Fetch all users except the current user
    response = supabase.table("users").select("uid, display_name, total_xp").neq("uid", uid).execute()
    return {"community": response.data}


@router.post("/partners")
async def add_partner(payload: PartnerAdd, uid: str = Depends(verify_supabase_token)):
    doc_data = {
        "user_id": uid,
        "partner_id": payload.partner_id
    }
    # Insert ignore duplicates
    try:
        response = supabase.table("partnerships").insert(doc_data).execute()
        return {"status": "success", "partner_added": payload.partner_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Could not add partner. They may already be added.")


@router.get("/partners")
async def get_my_partners(uid: str = Depends(verify_supabase_token)):
    # Join users table through the partnerships table
    response = supabase.table("partnerships") \
        .select("partner_id, users!partnerships_partner_id_fkey(display_name, total_xp)") \
        .eq("user_id", uid).execute()

    partners = []
    for row in response.data:
        user_data = row.get("users", {})
        partners.append({
            "uid": row["partner_id"],
            "display_name": user_data.get("display_name", "Unknown"),
            "total_xp": user_data.get("total_xp", 0)
        })
    return {"partners": partners}