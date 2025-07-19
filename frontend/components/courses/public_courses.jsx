import React, { useState, useEffect } from "react";
import Navbar from "../navbar/navbar";
import NewCourses from "../courserelated/new_courses";
import "./public_courses.css";
import axios from "axios";

const PublicCourses = () => {
  const [searchText, setSearchText] = useState("");
  const [recentCourseIds, setRecentCourseIds] = useState([]);

  useEffect(() => {
    const fetchRecentCourses = async () => {
      try {
        const token = localStorage.getItem("token");
        const response = await axios.get("/api/courses/recent", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        const ids = response.data.map((course) => course.courseId);
        setRecentCourseIds(ids);
      } catch (error) {
        console.error("Failed to fetch recent courses:", error);
      }
    };

    fetchRecentCourses();
  }, []);

  return (
    <>
      <div className="courses-body">
        <Navbar />
        <div className="courses-container">
          <div className="new-course">
            <div className="search-bar">
              <input
                className="search"
                type="text"
                placeholder="Search courses here..."
                value={searchText}
                onChange={(e) => setSearchText(e.target.value.trimStart())}
              />
              <img src="./search.png" alt="img" />
            </div>
          </div>
          <div className="course-cards">
            <NewCourses searchText={searchText} visibility="public" showclass={true}/>
          </div>
        </div>
      </div>
    </>
  );
};

export default PublicCourses;
