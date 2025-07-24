# import os
# import json
# from fastapi import APIRouter, HTTPException
# from firebase_admin import firestore
# from firebase_creds import db
# import google.generativeai as genai
# from dotenv import load_dotenv

# router = APIRouter()

# load_dotenv()
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# @router.post("/generate-prompt")
# async def generate_prompt(data: dict):
#     uid = data.get("uid")
#     courseId = data.get("courseId")
#     topicIndex = data.get("topicIndex")

#     if not uid or courseId is None or topicIndex is None:
#         raise HTTPException(status_code=400, detail="Missing required data")

#     # Step 1: Get student profile
#     user_ref = db.collection("users").document(uid)
#     user_doc = user_ref.get()
#     if not user_doc.exists:
#         raise HTTPException(status_code=404, detail="User data not found")

#     user_data = user_doc.to_dict()

#     # Step 2: Search course
#     visibility_types = ["public", "private"]
#     topic_data = None
#     subject = ""
#     topic_title = ""
#     topic_description = ""
#     vectorUrl = ""

#     for visibility in visibility_types:
#         course_doc = db.collection("courses").document(visibility).get()
#         if not course_doc.exists:
#             continue

#         courses_data = course_doc.to_dict()

#         for class_key, subjects in courses_data.items():
#             for subject_key, courses in subjects.items():
#                 if courseId in courses:
#                     course = courses[courseId]
#                     topics = course.get("listOfTopics", [])
#                     vectorUrl = course.get("vectorUrl", "")
#                     if topicIndex < len(topics):
#                         topic_data = topics[topicIndex]
#                         subject = subject_key
#                         topic_title = topic_data.get("name", f"Topic {topicIndex+1}")
#                         topic_description = topic_data.get("description", "")
#                     break

#     if not topic_data:
#         raise HTTPException(status_code=404, detail="Topic not found")

#     # Step 3: Format the prompt
#     prompt = f"""
# You are an AI tutor teaching a specific topic to a student. Use the student's profile and preferences to guide the tone and content style.

# Student details:
# - Name: {user_data.get("name", "Student")}
# - Age: {user_data.get("age", "Unknown")}
# - Hobbies: {', '.join(user_data.get("hobbies", []))}
# - Favorite Shows: {user_data.get("favshow", "None")}

# Pedagogy summary:
# "{user_data.get("pedagogy", "No preference specified")}"  
# (This is a short description of the student's preferred learning methods, strengths, or weaknesses. Use this to personalize your response.)

# You are teaching the topic: "{topic_title}"  
# Subject: "{subject}"  
# Topic description: "{topic_description}"

# The teaching material is available in the provided PDF (vectorized for reference): {vectorUrl}. You must use this material to generate the content.

# Return your output in this exact JSON format:

# {{
#   "explanation": "string",
#   "example": "string",
#   "mcq": {{
#     "question": "string",
#     "options": ["string", "string", "string", "string"],
#     "correct_answer": "string"
#   }}
# }}

# Guidelines:
# - The explanation should be 3–5 simple, engaging sentences suitable for a {user_data.get("age", "young")} year-old.
# - The example must relate to the student’s hobbies or favorite shows, if possible.
# - The MCQ must directly test the concept taught and have exactly 4 options with only 1 correct answer.
# - Format strictly as per the JSON structure. Do not include explanations outside the format.
# - Personalize the tone and examples according to the student’s preferences and pedagogy profile.
# """
    
#     try:
#         model = genai.GenerativeModel("gemini-2.0-flash")
#         response = model.generate_content(prompt)
#         text_output = response.text.strip()
#         print("Gemini raw output:", text_output)

#         # Safely parse output
#         llm_output = json.loads(text_output)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error getting/parsing Gemini response: {str(e)}")

#     # Step 5: Store response in Firestore
#     user_course_ref = db.collection("userCourseAccess").document(uid)
#     user_course_doc = user_course_ref.get()

#     if not user_course_doc.exists():
#         raise HTTPException(status_code=404, detail="User course access not found")

#     field_path = f"{courseId}.listOfTopics.{topicIndex}"
#     updates = {
#         f"{field_path}.explanation": llm_output.get("explanation", ""),
#         f"{field_path}.example": llm_output.get("example", ""),
#         f"{field_path}.mcq": llm_output.get("mcq", {}),
#     }

#     try:
#         user_course_ref.update(updates)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error updating Firestore: {str(e)}")

#     return {"message": "Prompt generated and stored successfully", "llm_output": llm_output}

import os
import json
import requests
import zipfile
import tempfile
from fastapi import APIRouter, HTTPException
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableSequence
from langchain.chains import LLMChain
from langchain.text_splitter import RecursiveCharacterTextSplitter
from firebase_admin import firestore
from firebase_creds import db
import google.generativeai as genai
from dotenv import load_dotenv

router = APIRouter()

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise Exception("GOOGLE_API_KEY is missing from environment variables")

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=GOOGLE_API_KEY)
# genai.configure(api_key=GOOGLE_API_KEY)

def get_vector_content(vector_url: str, query: str, k: int = 5) -> str:
    response = requests.get(vector_url)
    if response.status_code != 200:
        raise Exception("Failed to download vector zip")

    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = os.path.join(tmpdir, "vectorstore.zip")
        with open(zip_path, "wb") as f:
            f.write(response.content)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(tmpdir)

        vector_store = FAISS.load_local(tmpdir, GoogleGenerativeAIEmbeddings(model="models/embedding-001"), allow_dangerous_deserialization=True)

        docs = vector_store.similarity_search(query, k=k)
        return "\n".join(doc.page_content for doc in docs)

@router.post("/generate-prompt")
async def generate_prompt(data: dict):
    uid = data.get("uid")
    courseId = data.get("courseId")
    topicIndex = data.get("topicIndex")

    if not uid or courseId is None or topicIndex is None:
        raise HTTPException(status_code=400, detail="Missing required data")

    # Step 1: Get student profile
    user_ref = db.collection("users").document(uid)
    user_doc = user_ref.get()
    if not user_doc.exists:
        raise HTTPException(status_code=404, detail="User data not found")

    user_data = user_doc.to_dict()

    # Step 2: Search course
    visibility_types = ["public", "private"]
    topic_data = None
    subject = ""
    topic_title = ""
    topic_description = ""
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

    prompt = PromptTemplate.from_template(
    """
You are an AI tutor teaching a specific topic to a student. Use the student's profile and preferences to guide the tone and content style.

Student details:
- Name: {name}
- Age: {age}
- Hobbies: {hobbies}
- Favorite Shows: {favshow}

Pedagogy summary:
"{pedagogy}"  
(This is a short description of the student's preferred learning methods, strengths, or weaknesses. Use this to personalize your response.)

You are teaching the topic: "{topic_title}"  
Subject: "{subject}"  
Topic description: "{topic_description}"

The teaching material is available in the provided PDF (vectorized for reference): {vectorText}. You must use this material to generate the content.

Return your output in this exact JSON format:

{{
  "explanation": "string",
  "example": "string",
  "mcq": {{
    "question": "string",
    "options": ["string", "string", "string", "string"],
    "correct_answer": "string"
  }}
}}

Guidelines:
- The explanation should be 3–5 simple, engaging sentences suitable for a {age} year-old.
- The example must relate to the student’s hobbies or favorite shows, if possible.
- The MCQ must directly test the concept taught and have exactly 4 options with only 1 correct answer.
- Format strictly as per the JSON structure. Do not include explanations outside the format.
- Personalize the tone and examples according to the student’s preferences and pedagogy profile.
""")

# Step 5: Run LLM with context
    chain = prompt | llm

    response = chain.invoke({
        "name": user_data.get("name", "Student"),
        "age": user_data.get("age", "young"),
        "hobbies": ", ".join(user_data.get("hobbies", [])),
        "favshow": user_data.get("favshow", "None"),
        "pedagogy": user_data.get("pedagogy", "No preference specified"),
        "topic_title": topic_title,
        "subject": subject,
        "topic_description": topic_description,
        "vectorText": vectorText,
    })

    text_output = response.content.strip() if hasattr(response, "content") else str(response).strip()
    if text_output.startswith("```json"):
        text_output = text_output.strip("`")  # remove all backticks
        text_output = text_output.replace("json", "", 1).strip()
    print("Gemini raw output:", text_output)

    if not text_output:
        raise HTTPException(status_code=500, detail="Empty response from Gemini.")

    # Safely parse output
    try:
        llm_output = json.loads(text_output)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Invalid JSON from Gemini: {str(e)}")

    # Step 5: Store response in Firestore
    user_course_ref = db.collection("userCourseAccess").document(uid)
    user_course_doc = user_course_ref.get()

    if not user_course_doc.exists:
        raise HTTPException(status_code=404, detail="User course access not found")

    # field_path = f"{courseId}.listOfTopics.{topicIndex}"
    list_of_topics = user_course_doc.to_dict().get(courseId, {}).get("listOfTopics", [])

    if topicIndex >= len(list_of_topics):
        raise HTTPException(status_code=400, detail="Topic index out of range")

    existing_data = list_of_topics[topicIndex]

    merged_topic_data = {
        **existing_data, 
        "explanation": llm_output.get("explanation", ""),
        "example": llm_output.get("example", ""),
        "mcq": llm_output.get("mcq", {}),
    }

    list_of_topics[topicIndex] = merged_topic_data

    updates = {
        f"{courseId}.listOfTopics": list_of_topics
    }

    try:
        user_course_ref.update(updates)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating Firestore: {str(e)}")

    return {"message": "Prompt generated and stored successfully", "llm_output": llm_output}