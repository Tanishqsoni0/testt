from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, field_validator, EmailStr
from name import validate_name
from age import validate_age
from username import validate_username
from gmail import validate_email
from password import validate_password, hash_password
from firebase_admin import auth as firebase_auth
from firebase_creds import db

router = APIRouter()

class SignUpData(BaseModel):
    name: str
    username: str
    age: int
    gender: str
    email: EmailStr
    password: str
    hobbies: list[str] = []
    favshow: str = ""
    pedagogy: str = "Learns best through examples and visual analogies. Needs brief, focused content and reinforcement questions."

    @field_validator("name")
    @classmethod
    def validate_name_field(cls, v):
        return validate_name(v)
    
    @field_validator("username")
    @classmethod
    def validate_username_field(cls, v):
        return validate_username(v)

    @field_validator("age")
    @classmethod
    def validate_age_field(cls, v):
        return validate_age(v)
    
    @field_validator("email")
    @classmethod
    def validate_email_field(cls, v):
        return validate_email(v)

@router.post("/register")
async def register_user(data: SignUpData):

    existing_user = db.collection("users").where("username", "==", data.username).get()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    validate_password(data.password)
    hashed_pw = hash_password(data.password)

    try:
        user = firebase_auth.create_user(
            email=data.email,
            password=data.password,
            display_name=data.name
        )
        uid = user.uid

        user_data = data.model_dump()
        user_data["password"] = hashed_pw
        user_data["password_length"] = len(data.password)
        db.collection("users").document(uid).set(user_data)

        return {"success": True, "uid": uid}

    except firebase_auth.EmailAlreadyExistsError:
        raise HTTPException(status_code=400, detail="Email already in use")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")