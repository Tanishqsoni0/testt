from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from user_profile import router as profile_router
from register import router as register_router
from login import router as login_router
from change_password import router as change_password_router
from courses import router as courses_router
from upload_pdfs import router as upload_pdfs_router
from generate_prompt import router as generate_prompt_router
from llm_feedback import router as llm_feedback_router
from ask_doubt import router as ask_doubt_router
app = FastAPI()

origins = [
    "https://kyoivue.vercel.app","https://www.valdidar.com","http://www.valdidar.com","http://localhost:5173"  
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      
    allow_credentials=True,
    allow_methods=["*"],        
    allow_headers=["*"],        
)

app.include_router(profile_router)
app.include_router(register_router)
app.include_router(login_router)
app.include_router(change_password_router)
app.include_router(courses_router)
app.include_router(upload_pdfs_router)
app.include_router(generate_prompt_router)
app.include_router(llm_feedback_router)
app.include_router(ask_doubt_router)
