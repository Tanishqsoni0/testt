import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { doc, getDoc } from "firebase/firestore";
import { db } from "../../../firebase";
import { Link } from "react-router-dom";
import { toast } from "react-toastify";
import "./learning_course.css";

const LearningCourse = () => {
  const { courseId } = useParams();
  const [topics, setTopics] = useState([]);
  const [nameOfChapter, setnameOfChater] = useState("");
  const [currentTopicIndex, setCurrentTopicIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [courseFound, setCourseFound] = useState(false);

  const user = JSON.parse(localStorage.getItem("user"));
  const userUID = user?.uid;

  const handleStartTopic = async () => {
  try {
    const res = await fetch("http://localhost:8000/generate-prompt", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        uid: userUID,
        courseId: courseId,
        topicIndex: currentTopicIndex,
      }),
      credentials: "include",
    });

    const data = await res.json();
    if (res.ok) {
      console.log("Prompt:\n", data.prompt);
      // send `data.prompt` to your OpenAI/LLM function
    } else {
      toast.error(data.detail || "Failed to generate prompt");
    }
  } catch (err) {
    toast.error("Something went wrong");
  }
};


  useEffect(() => {
    const fetchCourse = async () => {
      if (!userUID || !courseId) {
        console.log("Missing userUID or courseId", userUID, courseId);
        return;
      }
      console.log(userUID, courseId);
      try {
        const visibilityTypes = ["public", "private"];

        let found = false;

        for (const visibility of visibilityTypes) {
          const docRef = doc(db, "courses", visibility);
          const docSnap = await getDoc(docRef);

          if (!docSnap.exists) continue;

          const data = docSnap.data();

          for (const classKey in data) {
            const subjects = data[classKey];

            for (const subjectKey in subjects) {
              const courses = subjects[subjectKey];

              if (courses.hasOwnProperty(courseId)) {
                const courseData = courses[courseId];
                setCourseFound(true);
                setTopics(courseData.listOfTopics || []);
                setnameOfChater(courseData.nameOfChapter || "Untitled Course");
                found = true;
                setLoading(false);
                return;
              }
            }
          }
        }

        if (!found) {
          console.log("Course not found");
          setCourseFound(false);
        }
      } catch (error) {
        console.error("Error fetching course:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchCourse();
  }, [userUID, courseId]);

  if (loading) return <div>Loading course...</div>;
  if (!courseFound) return <div>Course not found!</div>;

  return (
    <div className="learning-page">
      <div className="sidebar">
        <Link to="/home" className="home-link">
          Go back to courses
        </Link>
        <h2>{nameOfChapter}</h2>
        <ul>
          {topics.map((topicObj, index) => (
            <li
              key={index}
              className={index === currentTopicIndex ? "active-topic" : ""}
              onClick={() => setCurrentTopicIndex(index)}
              style={{ cursor: "pointer", padding: "5px 0" }}
            >
              {topicObj.name || `Topic ${index + 1}`}
            </li>
          ))}
        </ul>
      </div>

      <div className="content-area">
        {topics.length > 0 ? (
          <>
            <h1>
              {topics[currentTopicIndex].name ||
                `Topic ${currentTopicIndex + 1}`}
            </h1>
            <button onClick={handleStartTopic}>Start Topic</button>
          </>
        ) : (
          <h1>No topics available</h1>
        )}
      </div>
    </div>
  );
};

export default LearningCourse;
