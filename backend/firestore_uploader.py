from firebase_creds import db
import re

def humanize_chapter_name(name):
    # Add space before every capital letter (if any)
    spaced = re.sub(r'(?<!^)(?=[A-Z])', ' ', name)

    # Capitalize each word
    return spaced.title()

def upload_to_firestore(course_id, subject, topics, course_description, vector_url, madeBy="admin", visibility="public", **kwargs,):

    doc_ref = db.collection("courses").document(visibility)

    chapter_data = {
        "visibility": visibility,
        "madeBy": madeBy,
        "listOfTopics": topics,
        "courseDescription": course_description,
        "vectorUrl": vector_url,
    }

    if visibility == "public":
        class_num = kwargs.get("class_num")
        chapter_num = kwargs.get("chapter_num")
        chapter_name = kwargs.get("chapter_name")

        if not all([class_num, chapter_num, chapter_name]):
            raise ValueError("Missing class_num, chapter_num, or chapter_name for public")

        chapter_data["chapterNum"] = chapter_num
        chapter_data["nameOfChapter"] = humanize_chapter_name(chapter_name)

        doc_ref.set({
            f"Class {class_num}": {
                subject: {
                    course_id: chapter_data
                }
            }
        }, merge=True)

    elif visibility == "private":

        madeByUID = kwargs.get("madeByUID")
        topicName = kwargs.get("topicName")
        
        if not all([subject, madeBy,topicName]):
            raise ValueError("Missing subject or madeBy or topicName for private")

        chapter_data["topicName"] = humanize_chapter_name(topicName)
        
        doc_ref.set({
            madeByUID: {
                subject: {
                    course_id: chapter_data
                }
            }
        }, merge=True)

    else:
        raise ValueError("Visibility must be either 'public' or 'private'")


def chapter_exists_in_firestore(visibility="public", **kwargs):
    doc_ref = db.collection("courses").document(visibility)
    snapshot = doc_ref.get()

    if not snapshot.exists:
        return False

    data = snapshot.to_dict()

    if visibility == "public":
        class_num = kwargs.get("class_num")
        subject = kwargs.get("subject")
        chapter_num = kwargs.get("chapter_num")

        if not class_num or not subject or not chapter_num:
            raise ValueError("Missing class_num, subject, or chapter_num for public")
        
        class_key = f"Class {class_num}"

        if class_key not in data:
            return False

        if subject not in data[class_key]:
            return False

        subject_data = data[class_key][subject]

        for chapter_data in subject_data.values():
            if chapter_data.get("chapterNum") == chapter_num:
                return True
        return False

    elif visibility == "private":
        madeByUID = kwargs.get("madeByUID")
        madeBy = kwargs.get("madeBy")
        subject = kwargs.get("subject")
        topicName = kwargs.get("topicName")

        if not madeByUID or not madeBy or not subject or not topicName:
            raise ValueError("Missing madeByUID, madeBy, subject, or topicName for private")

        if madeByUID not in data:
            print("❌ madeByUID not in data:", madeByUID, list(data.keys()))
            return False

        if subject not in data[madeByUID]:
            print("❌ subject not in madeBy data:", subject, list(data[madeByUID].keys()))
            return False

        subject_data = data[madeByUID][subject]
        print(topicName)
        topicName=humanize_chapter_name(topicName)
        print(topicName)
        for chapter_data in subject_data.values():
            if chapter_data.get("topicName") == topicName:
                return True
        print("❌ topicName not found in subject data:", topicName)
        return False

    else:
        raise ValueError("Invalid visibility value. Must be 'public' or 'private'")