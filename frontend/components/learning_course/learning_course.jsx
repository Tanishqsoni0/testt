import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { doc, getDoc } from "firebase/firestore";
import { db } from "../../../firebase";
import "./learning_course.css";

const LearningCourse = () => {
  const { courseId } = useParams();
  const [topics, setTopics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [courseFound, setCourseFound] = useState(false);

  const user = JSON.parse(localStorage.getItem("user"));
  const userUID = user?.uid;

  useEffect(() => {
  const fetchCourse = async () => {
    if (!userUID || !courseId) {
      console.log("Missing userUID or courseId", userUID, courseId);
      return;
    }
    console.log(userUID,courseId);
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
        <h2>Course Topics</h2>
        <ul>
          {topics.map((topicObj, index) => (
          <div key={index}>{topicObj.name || `Topic ${index + 1}`}</div>
          ))}
        </ul>
      </div>
      <div className="content-area">
        <h1>Select a topic from the left</h1>
        {/* You can later add dynamic rendering here based on selected topic */}
      </div>
    </div>
  );
};

export default LearningCourse;
