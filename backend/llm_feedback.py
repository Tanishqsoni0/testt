import os
from fastapi import APIRouter, HTTPException
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

router = APIRouter()

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise Exception("GOOGLE_API_KEY is missing from environment variables")

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=GOOGLE_API_KEY)

@router.post("/llm-feedback")
async def llm_feedback(data: dict):
    question = data.get("question")
    selected_option = data.get("selectedOption")
    correct_answer = data.get("correctAnswer")
    user_reason = data.get("userReason")

    if not question or not selected_option or not correct_answer or not user_reason:
        raise HTTPException(status_code=400, detail="Missing required data")

    prompt = PromptTemplate.from_template(
    """
        You are an AI tutor.\n
        MCQ Question: {question}\n
        Student chose: {selectedOption}\n
        Correct answer: {correctAnswer}\n
        Student's reasoning: {userReason}\n\n
        Explain in a clear and friendly way why the selected answer is incorrect, and also explain the correct answer.
    """)

    chain = prompt | llm

    response = chain.invoke({
      "question": question,
      "selectedOption": selected_option,
      "correctAnswer": correct_answer,
      "userReason": user_reason
    })

    try:
        explanation = response.content.strip()
        return {"explanation": explanation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))