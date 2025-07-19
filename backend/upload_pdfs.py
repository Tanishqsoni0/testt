from fastapi import APIRouter, UploadFile, File, Form, Header, HTTPException
import uuid
import os
from tempfile import NamedTemporaryFile
from process_pdfs import extract_topics, build_vector_store
from firestore_uploader import upload_to_firestore, chapter_exists_in_firestore
from cloudinary_uploader import vector_exists_on_cloudinary
from user_profile import verify_token

router = APIRouter()

@router.post("/api/upload_course")
async def ingest_local_pdf(
    pdf: UploadFile = File(...),
    topicName: str = Form(...),
    subject: str = Form(...),
    madeBy: str = Form(...),
    authorization: str = Header(...)
):
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid authorization header format")

    token = authorization.split(" ")[1]
    madeByUID = verify_token(token)
    
    try:
        print("📥 Received file:", pdf.filename)
        # Save the uploaded PDF temporarily
        suffix = os.path.splitext(pdf.filename)[1]
        with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await pdf.read())
            temp_pdf_path = tmp.name
        print("✅ PDF saved at:", temp_pdf_path)    

        extraction = extract_topics(temp_pdf_path)
        course_description = extraction.get("course_description", "")
        topics = extraction.get("topics", [])
        print("📚 Topics extracted:", topics)

        # Prepare Firestore data
        course_id = str(uuid.uuid4())

        safe_topic= topicName.lower()
        vector_public_id = f"AI_Teacher/Vectors/Public/{subject} {safe_topic} {madeBy} vectorstore"

        if vector_exists_on_cloudinary(vector_public_id):
            print(f"⚠️ Skipping vector (already exists): {vector_public_id}")
            return {"message": "Vector already exists, skipping vector upload"}

        if chapter_exists_in_firestore(visibility="private",madeByUID=madeByUID, madeBy=madeBy, subject=subject, topicName=topicName):
            print(f"⚠️ Skipping Firestore (already exists): {subject}/{topicName}")
            return {"message": "Course already exists, skipping course upload"}

        vector_url = build_vector_store(
            temp_pdf_path,
            visibility="private",
            topic_name=topicName,
            subject=subject,
            madeBy=madeBy
        )

        try:
            vector_url = build_vector_store(
                temp_pdf_path,
                visibility="private",
                topic_name=topicName,
                subject=subject,
                madeBy=madeBy
            )
        except ValueError as ve:
            return {"message": str(ve)}  # ✅ Early return — skips Firestore upload

        print("📦 Vector URL:", vector_url)

        upload_to_firestore(
            course_id,
            subject,
            topics,
            course_description,
            vector_url,
            madeBy=madeBy,          
            visibility="private",
            madeByUID=madeByUID,
            topicName=topicName
        )

        print("🔥 Firestore upload complete")

        return {"message": "Course processed successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
