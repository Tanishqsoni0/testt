import re
from fastapi import HTTPException

def validate_name(name: str):
    if not re.match(r'^[A-Za-z][A-Za-z\s]*$', name):
        raise HTTPException(status_code=400, detail="Invalid name format")
    return name
