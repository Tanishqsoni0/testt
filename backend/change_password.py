from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from firebase_admin import auth as firebase_auth
from firebase_creds import db
from password import validate_password, hash_password, verify_password

router = APIRouter()

class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str

@router.post("/change-password")
async def change_password(
    data: PasswordChangeRequest,
    authorization: str = Header(...)
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid authorization header")

    token = authorization.split(" ")[1]
    try:
        decoded_token = firebase_auth.verify_id_token(token)
        uid = decoded_token["uid"]
    except:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    doc_ref = db.collection("users").document(uid)
    doc = doc_ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="User not found")

    user_data = doc.to_dict()
    stored_hash = user_data.get("password")
    if not stored_hash:
        raise HTTPException(status_code=500, detail="No password hash stored")

    if not verify_password(data.current_password, stored_hash):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    validate_password(data.new_password)
    new_hash = hash_password(data.new_password)

    doc_ref.update({
        "password": new_hash,
        "password_length": len(data.new_password)
    })

    return {"success": True, "message": "Password changed successfully"}
