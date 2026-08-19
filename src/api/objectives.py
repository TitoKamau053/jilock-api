from fastapi import APIRouter, Depends, HTTPException
from config.supabase_config import supabase
from src.schemas.request_models import ObjectiveCreate, ObjectiveUpdate
from src.api.auth import verify_supabase_token
from datetime import datetime, timezone

router = APIRouter(prefix="/api/objectives", tags=["Objectives"])


@router.post("")
async def create_objective(
        payload: ObjectiveCreate,
        uid: str = Depends(verify_supabase_token)
):
    now = datetime.now(timezone.utc).isoformat()
    doc_data = {
        "uid": uid,
        "title": payload.title,
        "category": payload.category,
        "duration_type": payload.duration_type,
        "due_date": payload.due_date.isoformat(),
        "status": "Pending",
        "created_at": now,
        "last_modified": now,
    }

    response = supabase.table("objectives").insert(doc_data).execute()
    return response.data[0]


@router.get("")
async def list_objectives(
        duration_type: str | None = None,
        status: str | None = None,
        uid: str = Depends(verify_supabase_token)
):
    query = supabase.table("objectives").select("*").eq("uid", uid)

    if duration_type:
        query = query.eq("duration_type", duration_type)
    if status:
        query = query.eq("status", status)

    response = query.execute()
    return {"objectives": response.data}


@router.get("/{objective_id}")
async def get_objective(objective_id: str, uid: str = Depends(verify_supabase_token)):
    response = supabase.table("objectives").select("*").eq("id", objective_id).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Objective not found.")

    data = response.data[0]
    if data.get("uid") != uid:
        raise HTTPException(status_code=403, detail="Not authorized.")

    return data


@router.patch("/{objective_id}")
async def update_objective(
        objective_id: str,
        payload: ObjectiveUpdate,
        uid: str = Depends(verify_supabase_token)
):
    # Verify ownership
    existing = supabase.table("objectives").select("uid").eq("id", objective_id).execute()
    if not existing.data or existing.data[0].get("uid") != uid:
        raise HTTPException(status_code=403, detail="Not authorized or not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "due_date" in update_data and update_data["due_date"] is not None:
        update_data["due_date"] = update_data["due_date"].isoformat()
    update_data["last_modified"] = datetime.now(timezone.utc).isoformat()

    response = supabase.table("objectives").update(update_data).eq("id", objective_id).execute()
    return response.data[0]


@router.delete("/{objective_id}")
async def delete_objective(objective_id: str, uid: str = Depends(verify_supabase_token)):
    existing = supabase.table("objectives").select("uid").eq("id", objective_id).execute()
    if not existing.data or existing.data[0].get("uid") != uid:
        raise HTTPException(status_code=403, detail="Not authorized or not found.")

    supabase.table("objectives").delete().eq("id", objective_id).execute()
    return {"status": "deleted", "id": objective_id}