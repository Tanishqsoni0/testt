import cloudinary
import cloudinary.uploader
import os
from dotenv import load_dotenv

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

def upload_pdf_to_cloudinary(local_folder="../public/pdfs", cloud_folder="AI_Teacher/PDFs"):
    if not os.path.exists(local_folder):
        print(f"❌ Folder not found: {local_folder}")
        return

    for filename in os.listdir(local_folder):
        if filename.endswith(".pdf"):
            file_path = os.path.join(local_folder, filename)
            public_id = os.path.splitext(filename)[0]  # remove .pdf

            try:
                response = cloudinary.uploader.upload(
                    file_path,
                    resource_type="raw",
                    public_id=public_id,
                    folder=cloud_folder,
                    overwrite=True
                )
                print(f"✅ Uploaded {filename} → {response['secure_url']}")
            except Exception as e:
                print(f"❌ Failed to upload {filename} → {e}")

def vector_exists_on_cloudinary(public_id):
    try:
        cloudinary.api.resource(public_id, resource_type="raw")
        return True
    except cloudinary.exceptions.NotFound:
        return False

if __name__ == "__main__":
    upload_pdf_to_cloudinary()