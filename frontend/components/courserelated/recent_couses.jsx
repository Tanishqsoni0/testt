import React, { useEffect, useState } from "react";
import axios from "axios";
import { Link } from "react-router-dom";
import CourseCard from "./coursecard";

const RecentCourses = ({showclass = true}) => {
  const [courses, setCourses] = useState([]);
  const [selectedCourse, setSelectedCourse] = useState(null);

  useEffect(() => {
    const fetchCourses = async () => {
      try {
        const res = await axios.get("/api/courses/recent", {
          headers: {
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
        });
        setCourses(res.data);
      } catch (error) {
        console.error("Error fetching courses:", error);
      }
    };

    fetchCourses();
  }, []);

  return (
    <div className="courses">
      <CourseCard
        courses={courses}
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
              {selectedCourse.description || "No description available."}
            </p>
              <Link to={`/learn/${selectedCourse.courseId}`}>
                <button className="start-course-btn">Continue Learning</button>
              </Link>            
          </div>
        </div>
      )}
    </div>
  );
};

export default RecentCourses;
