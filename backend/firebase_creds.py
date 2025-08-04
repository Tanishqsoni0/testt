import os, json
import firebase_admin
from firebase_admin import credentials, firestore, auth
from dotenv import load_dotenv

load_dotenv()

cred_data = json.loads(os.environ['FIREBASE_ADMIN_CREDENTIALS'])
cred = credentials.Certificate(cred_data)
firebase_admin.initialize_app(cred)
db = firestore.client()