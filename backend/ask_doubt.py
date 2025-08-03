import os
from fastapi import APIRouter, HTTPException
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from firebase_creds import db
from generate_prompt import get_vector_content
from dotenv import load_dotenv

router = APIRouter()

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise Exception("GOOGLE_API_KEY is missing from environment variables")

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=GOOGLE_API_KEY)



@router.post("/api/ask-doubt")
async def ask_doubt(data: dict):
    question = data.get("question")
    courseId = data.get("courseId")
    topicIndex = data.get("topicIndex")

    visibility_types = ["public", "private"]
    vectorUrl = ""

    for visibility in visibility_types:
        course_doc = db.collection("courses").document(visibility).get()
        if not course_doc.exists:
            continue

        courses_data = course_doc.to_dict()

        for class_key, subjects in courses_data.items():
            for subject_key, courses in subjects.items():
                if courseId in courses:
                    course = courses[courseId]
                    topics = course.get("listOfTopics", [])
                    vectorUrl = course.get("vectorUrl", "")
                    if topicIndex < len(topics):
                        topic_data = topics[topicIndex]
                        subject = subject_key
                        topic_title = topic_data.get("name", f"Topic {topicIndex+1}")
                        topic_description = topic_data.get("description", "")
                    break

    if not topic_data:
        raise HTTPException(status_code=404, detail="Topic not found")

    # Step 3: Format the prompt

    try:
        query = f"{topic_title} - {topic_description}"
        vectorText = get_vector_content(vectorUrl, query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector search failed: {str(e)}")
    
    try:
        prompt = PromptTemplate.from_template(
          """If the answer is found in the provided context, answer it with all available details.
If the answer is NOT in the provided context, start with:

"\n ⚠️ The question is not related to the uploaded PDF, but here's the response: \n"

Then proceed to answer the question normally, even if it's outside the context.

Context:
{vectorText}

Question:
{question}

Answer:"""
        )

        chain = prompt | llm

        response = chain.invoke({
          "vectorText": vectorText,
          "question": question,
          
        })
        answer = response.content.strip()
        return {"reply": answer}
    except Exception as e:
        return {"reply": "Sorry, I couldn't answer your doubt right now."}
