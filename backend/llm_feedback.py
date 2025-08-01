import os
from fastapi import APIRouter, HTTPException
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from firebase_creds import db
from dotenv import load_dotenv

router = APIRouter()

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise Exception("GOOGLE_API_KEY is missing from environment variables")

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=GOOGLE_API_KEY)

@router.post("/llm-feedback")
async def llm_feedback(data: dict):
    uid = data.get("uid")
    courseId = data.get("courseId")
    topicIndex = data.get("topicIndex")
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

        user_course_ref = db.collection("userCourseAccess").document(uid)
        user_course_doc = user_course_ref.get()

        if not user_course_doc.exists:
            raise HTTPException(status_code=404, detail="User course access not found")

        list_of_topics = user_course_doc.to_dict().get(courseId, {}).get("listOfTopics", [])

        if topicIndex >= len(list_of_topics):
            raise HTTPException(status_code=400, detail="Topic index out of range")

        existing_data = list_of_topics[topicIndex]
        already_generated = all([
            existing_data.get("optionMarked"),
            existing_data.get("studentExplanation"),
            existing_data.get("llmFeedback"),
        ])

        if already_generated:
            return {
                "message": "Feedback already generated for this topic.",
                "selectedOption": existing_data.get("optionMarked"),
                "userReason": existing_data.get("studentExplanation"),
                "explanation": existing_data.get("llmFeedback"),
                
            }
        
        list_of_topics = user_course_doc.to_dict().get(courseId, {}).get("listOfTopics", [])

        if topicIndex >= len(list_of_topics):
            raise HTTPException(status_code=400, detail="Topic index out of range")

        existing_data = list_of_topics[topicIndex]

        merged_topic_data = {
            **existing_data, 
            "optionMarked": selected_option,
            "studentExplanation": user_reason,
            "llmFeedback": explanation
        }

        list_of_topics[topicIndex] = merged_topic_data

        updates = {
            f"{courseId}.listOfTopics": list_of_topics
        }

        try:
            user_course_ref.update(updates)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error updating Firestore: {str(e)}")

        return {"explanation": explanation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
@router.post("/update-pedagogy")
async def llm_feedback(data: dict):
    currentPedagogy = data.get("currentPedagogy")
    uid = data.get("uid")
    user_reason = data.get("userReason")


    if not uid:
        raise HTTPException(status_code=400, detail="Missing required data")

    prompt = PromptTemplate.from_template(
        """
        You are an AI tutor. Here is the current learning profile (pedagogy) of a student:
        "{currentPedagogy}"

        The student's most recent mistake was: "{userReason}"

        Update the student's learning profile (pedagogy) as a paragraph, modifying it to reflect what should be adjusted for future topics. Be clear but concise. Keep it one paragraph only."""
    )

    chain = prompt | llm

    response = chain.invoke({
      "currentPedagogy" : currentPedagogy,
      "userReason": user_reason
    })

    try:
        newPedagogy = response.content.strip()

        user_course_ref = db.collection("users").document(uid)
        user_course_doc = user_course_ref.get()

        if not user_course_doc.exists:
            raise HTTPException(status_code=404, detail="User course access not found")

        updates = {
            "pedagogy": newPedagogy
        }

        try:
            user_course_ref.update(updates)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error updating Firestore: {str(e)}")

        return {"pedagogy": newPedagogy}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))