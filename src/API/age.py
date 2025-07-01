from fastapi import HTTPException

def validate_age(age: int) -> int:
    if not isinstance(age, int):
        raise HTTPException(status_code=400, detail="Age must be a number")
    if not (12 <= age <= 30):
        raise HTTPException(status_code=400, detail="Age must be between 12 and 30")
    return age
