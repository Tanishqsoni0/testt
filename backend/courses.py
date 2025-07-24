from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from firebase_admin import firestore
from firebase_admin import auth as firebase_auth
from firebase_creds import db
from datetime import datetime
from user_profile import verify_token

router = APIRouter()

class UpdateProgressRequest(BaseModel):
    user_id: str
    subject_id: str
    course_id: str
    topic_title: str

# @router.get("/api/subjects/class/{class_id}")
# def get_subjects_for_class(class_id: str):
#     try:
#         doc_ref = db.collection("courses").document("public")
#         doc_snapshot = doc_ref.get()

#         if not doc_snapshot.exists:
#             raise HTTPException(status_code=404, detail="Courses document not found")

#         public_data = doc_snapshot.to_dict()

#         if class_id not in public_data:
#             raise HTTPException(status_code=404, detail=f"Class '{class_id}' not found in Firestore")

#         class_data = public_data[class_id]

#         # Return the list of subjects (already contains subjectName and chapters)
#         if "subjects" not in class_data:
#             raise HTTPException(status_code=404, detail=f"No subjects found for class '{class_id}'")

#         return class_data["subjects"]

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/courses/recent")
def get_all_recent_courses(authorization: str = Header(...)):

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid authorization header format")
    
    token = authorization.split(" ")[1]
    uid = verify_token(token)
    print(f"Fetching recent courses for UID: {uid}")

    doc_ref = db.collection("userCourseAccess").document(uid)
    doc_snapshot = doc_ref.get()

    if not doc_snapshot.exists:
       print("No document found for user.")
       return []

    user_courses = doc_snapshot.to_dict()
    print(f"User course data: {user_courses}")
    recent = []

    for course_id, course_data in user_courses.items():
        last_opened = course_data.get("lastOpened")
        print(f"Checking {course_id} - lastOpened: {last_opened}")
        if last_opened:
            recent.append({
                "courseId": course_id,
                "chapterName": course_data.get("chapterName", ""),
                "subjectName": course_data.get("subjectName", ""),
                "class": course_data.get("class", ""),
                "lastOpened": last_opened,
                "progress": course_data.get("progress", 0),
                "chatHistory": course_data.get("chatHistory", []),
            })

    recent.sort(key=lambda x: x["lastOpened"], reverse=True)
    print(f"Returning {len(recent)} recent courses")
    return recent

@router.get("/api/public-courses")
def get_all_courses(visibility: str = "public"):
    doc_ref = db.collection("courses").document(visibility)
    snapshot = doc_ref.get()

    if not snapshot.exists:
        return HTTPException(status_code=404, detail="No public courses found.")

    data = snapshot.to_dict()
    all_courses = []

    for class_key, subjects in data.items():
        for subject_name, chapters in subjects.items():
            for course_id, chapter_data in chapters.items():
                all_courses.append({
                    "class": class_key,
                    "subjectName": subject_name,
                    "courseDescription": chapter_data.get("courseDescription", ""),
                    "courseId": course_id,
                    "listOfTopics": chapter_data.get("listOfTopics", []),
                    "chapterName": chapter_data.get("nameOfChapter", ""),
                    "madeBy": chapter_data.get("madeBy",""),
                })

    return all_courses

@router.get("/api/private-courses")
def get_all_courses( visibility: str = "private", authorization: str = Header(...)):

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid authorization header format")

    token = authorization.split(" ")[1]
    madeByUID = verify_token(token)

    doc_ref = db.collection("courses").document(visibility)
    snapshot = doc_ref.get()

    if not snapshot.exists:
        return HTTPException(status_code=404, detail="No private courses found.")

    private_data = snapshot.to_dict()
    if madeByUID not in private_data:
        return[]
    
    private_courses=private_data[madeByUID]
    all_courses = []

    for subject, courses in private_courses.items():
        for course_id, courses_data in courses.items():
                all_courses.append({
                "subjectName": subject,
                "courseDescription": courses_data.get("courseDescription", ""),
                "courseId": course_id,
                "listOfTopics": courses_data.get("listOfTopics", []),
                "chapterName": courses_data.get("topicName",""),
                "madeBy": courses_data.get("madeBy",""),
            })

    return all_courses

# @router.get("/api/user-progress/{user_id}")
# def get_user_progress(user_id: str):
#     try:
#         progress_ref = db.collection("user_progress")
#         docs = progress_ref.where("userId", "==", user_id).stream()
#         result = {}

#         for doc in docs:
#             data = doc.to_dict()
#             subject_id = data["subjectId"]
#             result[subject_id] = data.get("completed", {})

#         return result
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# @router.post("/api/user-progress/update")
# def update_progress(req: UpdateProgressRequest):
#     try:
#         doc_id = f"{req.user_id}_{req.subject_id}"
#         doc_ref = db.collection("user_progress").document(doc_id)
#         doc = doc_ref.get()

#         if doc.exists:
#             data = doc.to_dict()
#             completed = data.get("completed", {})

#             course_topics = completed.get(req.course_id, [])
#             if req.topic_title not in course_topics:
#                 course_topics.append(req.topic_title)
#                 completed[req.course_id] = course_topics
#                 doc_ref.update({"completed": completed})
#         else:
#             doc_ref.set({
#                 "userId": req.user_id,
#                 "subjectId": req.subject_id,
#                 "completed": {
#                     req.course_id: [req.topic_title]
#                 }
#             })

#         return {"message": "Progress updated"}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
