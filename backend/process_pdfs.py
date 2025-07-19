import os
import uuid
import fitz 
import shutil
import json
import ast
import re
import tempfile
import cloudinary
import cloudinary.api
import cloudinary.uploader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_community.document_loaders import PyMuPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from firestore_uploader import upload_to_firestore, chapter_exists_in_firestore
from cloudinary_uploader import vector_exists_on_cloudinary
from dotenv import load_dotenv

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  

embedding_model = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=GOOGLE_API_KEY)

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=GOOGLE_API_KEY)

def parse_filename(filename):
    """Extracts class, subject, chapter number, and chapter name from filename"""
    base = os.path.splitext(filename)[0]
    parts = base.split("_")
    class_num = parts[0].replace("class", "")
    subject = parts[1]
    chapter_num = parts[2].replace("ch", "").replace("chapter", "")
    chapter_name = "_".join(parts[3:])
    return class_num, subject, chapter_num, chapter_name

def extract_topics(pdf_path):

    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()

    prompt = PromptTemplate.from_template("""
    You are an intelligent academic assistant.

    Based on the following chapter content:

    {content}

    Your job is to:
    1. Summarize the **entire chapter** in 3–4 lines as a "course_description".
    2. Extract a list of **topics or subtopics**, and for each give a **1–2 line description**.

    Return your response as a **clean JSON** object in this format:

    {{
      "course_description": "Your short summary here.",
      "topics": [
        {{
          "name": "Topic 1 name",
          "description": "1–2 line summary of Topic 1"
        }},
        ...
      ]
    }}
    """)

    chain = LLMChain(llm=llm, prompt=prompt)

    try:
        raw_response = chain.run({"content": text[:15000]})

        # Clean and parse response
        cleaned = raw_response.strip()
        cleaned = re.sub(r"```(json)?", "", cleaned).strip()

        parsed = json.loads(cleaned)

        # Optional sanity check
        if "topics" in parsed and isinstance(parsed["topics"], list):
            return parsed

        return {"course_description": "No description", "topics": []}

    except Exception as e:
        print(f"❌ AI topic extraction failed: {e}")
        return {"course_description": "Extraction failed", "topics": []}


def build_vector_store(pdf_path, visibility="public", **kwargs):
    # Step 1: Load PDF
    loader = PyMuPDFLoader(pdf_path)
    pages = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = splitter.split_documents(pages)

    with tempfile.TemporaryDirectory() as temp_dir:
        # Step 2: Set vector filename and Cloudinary folder
        if visibility == "public":
            class_num = kwargs.get("class_num")
            subject = kwargs.get("subject")
            chapter_num = kwargs.get("chapter_num")

            if not class_num or not subject or not chapter_num:
                raise ValueError("Missing class_num, subject, or chapter_num for public upload")

            base_name = f"class{class_num} {subject} ch{chapter_num} vectorstore"
            cloud_folder = f"AI_Teacher/Vectors/Public"

        elif visibility == "private":
            topic_name = kwargs.get("topic_name")
            subject = kwargs.get("subject")
            madeBy = kwargs.get("madeBy")

            if not topic_name or not subject or not madeBy:
                raise ValueError("Missing topic_name, subject, or madeBy for private upload")

            safe_topic = topic_name.lower()
            base_name = f"{subject} {safe_topic} {madeBy} vectorstore"
            cloud_folder = f"AI_Teacher/Vectors/Private"

        else:
            raise ValueError("Visibility must be 'public' or 'private'")

        # Step 3: Save vector store
        vector_path = os.path.join(temp_dir, base_name)
        vectorstore = FAISS.from_documents(docs, embedding_model)
        vectorstore.save_local(vector_path)

        # Step 4: Zip the vector folder
        zip_path = os.path.join(temp_dir, f"{base_name}.zip")
        shutil.make_archive(zip_path.replace(".zip", ""), 'zip', vector_path)

        if os.path.getsize(zip_path) > 10 * 1024 * 1024:
            print("🚫 Vector file too large:", os.path.getsize(zip_path), "bytes")
            raise ValueError("Vector file too large. Max allowed size is 10 MB.")

        # Step 5: Upload to Cloudinary
        public_id = f"{cloud_folder}/{base_name}"
        upload_result = cloudinary.uploader.upload(
            zip_path,
            resource_type="raw",
            public_id=public_id,
            folder=cloud_folder,
            overwrite=True,
            use_filename=True,
            unique_filename=False
        )

    return upload_result["secure_url"]

def ingest_all_pdfs():

    local_folder = "../public/pdfs"
    pdf_files = [f for f in os.listdir(local_folder) if f.lower().endswith(".pdf")]

    for filename in pdf_files:
        try:
            print(f"\n🔍 Processing {filename}")

            pdf_path = os.path.join(local_folder, filename)
            
            class_num, subject, chapter_num, chapter_name = parse_filename(filename)

            extraction = extract_topics(pdf_path)
            course_description = extraction.get("course_description", "")
            topics = extraction.get("topics", [])

            course_id = str(uuid.uuid4())

            vector_public_id = f"AI_Teacher/Vectors/Public/class{class_num} {subject} ch{chapter_num} vectorstore"

            # Skip if vector already exists
            if vector_exists_on_cloudinary(vector_public_id):
                print(f"⚠️ Skipping vector (already exists): {vector_public_id}")
                continue

            # Skip if Firestore chapter already exists
            if chapter_exists_in_firestore(visibility="public",class_num=class_num, subject=subject, chapter_num=chapter_num):
                print(f"⚠️ Skipping Firestore (already exists): class{class_num}/{subject}/ch{chapter_num}")
                continue
            
            vector_url = build_vector_store(
                pdf_path,
                visibility="public",
                class_num=class_num,
                subject=subject,
                chapter_num=chapter_num
            )
 
            upload_to_firestore(course_id, subject, topics, course_description, vector_url, madeBy="admin", visibility="public", class_num=class_num, chapter_num=chapter_num, chapter_name=chapter_name )

            print(f"✅ Done: {filename}")

        except Exception as e:
            print(f"❌ Failed: {filename} → {e}")

if __name__ == "__main__":
    ingest_all_pdfs()

