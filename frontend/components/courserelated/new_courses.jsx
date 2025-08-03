import React, { useEffect, useState } from "react";
import axios from "axios";
import {
  doc,
  getDoc,
  setDoc,
  updateDoc,
  serverTimestamp,
} from "firebase/firestore";
import CourseCard from "./coursecard";
import { db } from "../../../firebase";
import { Link } from "react-router-dom";
import "./new_courses.css";

const NewCourses = ({
  searchText,
  visibility = "public",
  showclass = true,
}) => {
  const [courses, setCourses] = useState([]);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [userCourseAccess, setUserCourseAccess] = useState({});

  const user = JSON.parse(localStorage.getItem("user"));
  const userClass = user?.class;
  const userUID = user?.uid;

  useEffect(() => {
    const fetchCourses = async () => {
      try {
        const endpoint =
          visibility === "private"
            ? "/api/private-courses"
            : "/api/public-courses";

        const res = await axios.get(endpoint, {
          headers: {
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
        });

        // setCourses(res.data);
        const filtered = userClass
          ? res.data.filter((course) => course.class === `Class ${userClass}`)
          : res.data;

        setCourses(filtered);
      } catch (error) {
        console.error("Error fetching courses:", error);
      }
    };
    const fetchUserCourseAccess = async () => {
      if (!userUID) return;

      const userDocRef = doc(db, "userCourseAccess", userUID);
      const userDocSnap = await getDoc(userDocRef);
      if (userDocSnap.exists()) {
        setUserCourseAccess(userDocSnap.data());
      }
    };

    fetchCourses();
    fetchUserCourseAccess();
  }, []);

  const filteredCourses = searchText.trim()
    ? courses.filter((course) => {
        const query = searchText.toLowerCase();
        return (
          course.chapterName?.toLowerCase().includes(query) ||
          course.subjectName?.toLowerCase().includes(query)
        );
      })
    : courses;

  const handleStartCourse = async (course) => {
    if (!userUID) {
      alert("Please log in to start a course.");
      return;
    }

    const courseID = course.courseId;
    if (!courseID) {
      console.error("Missing chapter ID in course object:", course);
      return;
    }

    const userDocRef = doc(db, "userCourseAccess", userUID);

    const enrichedTopics = (course.listOfTopics || []).map((topic) => ({
      name: topic.name || "",
      description: topic.description || "",
      explanation: "",
      example: "",
      optionMarked: "",
      studentExplanation: "",
      llmFeedback: "",
      mcq: [],
    }));

    console.log("Enriched topics:", course.listOfTopics);
    
    const courseData = {
      chapterName: course.chapterName || "",
      ...(showclass && { class: course.class || "" }),
      subjectName: course.subjectName || "",
      progress: {
        totalTopics: enrichedTopics.length,
        completedTopics: 0,
        completedTopicIds: [],
      },
      listOfTopics: enrichedTopics,
      lastOpened: serverTimestamp(),
      chatHistory: [],
    };

    try {
      const userDocSnap = await getDoc(userDocRef);

      if (userDocSnap.exists()) {
        await updateDoc(userDocRef, {
          [courseID]: courseData,
        });
        setUserCourseAccess((prev) => ({
          ...prev,
          [courseID]: courseData,
        }));
      } else {
        await setDoc(userDocRef, {
          [courseID]: courseData,
        });
        setUserCourseAccess({ [courseID]: courseData });
      }

      console.log("Course started:", course);
    } catch (error) {
      console.error("Error starting course:", error);
    }
  };

  return (
    <div className="courses">
      <CourseCard
        courses={filteredCourses}
        showDetails={false}
        onCardClick={(course) => setSelectedCourse(course)}
      />
      {selectedCourse && (
        <div className="modal-overlay" onClick={() => setSelectedCourse(null)}>
          <div
            className="modal-content"
            onClick={(e) => e.stopPropagation()} // prevent close on content click
          >
            <h2>{selectedCourse.chapterName}</h2>
            <p>
              <strong>Subject:</strong> {selectedCourse.subjectName}
            </p>
            {showclass && (
              <p>
                <strong>Class:</strong> {selectedCourse.class}
              </p>
            )}
            <p>
              <strong>Made By:</strong> {selectedCourse.madeBy || "Unknown"}
            </p>
            <p>
              <strong>About:</strong>{" "}
              {selectedCourse.courseDescription || "No description available."}
            </p>

            {userCourseAccess[selectedCourse.courseId] ? (
              <Link to={`/learn/${selectedCourse.courseId}`}>
                <button className="start-course-btn">Continue Learning</button>
              </Link>
            ) : (
              <button
                className="start-course-btn"
                onClick={() => handleStartCourse(selectedCourse)}
              >
                Start Course
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default NewCourses;
