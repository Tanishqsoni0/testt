from pydantic import EmailStr, BaseModel, ValidationError
from fastapi import HTTPException

class EmailValidatorModel(BaseModel):
    email: EmailStr

def validate_email(email: str) -> str:
    try:
        email = email.strip().lower()  # optional normalization
        validated = EmailValidatorModel(email=email)
        return validated.email
    except ValidationError as e:
        print("ValidationError:", e)
        raise HTTPException(status_code=400, detail="Invalid email address")
