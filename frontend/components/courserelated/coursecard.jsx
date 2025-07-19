import React, { useState } from "react";
import "./coursecard.css";

const CourseCard = ({ courses, showDetails = true, onCardClick }) => {
  if (!courses.length) {
    return <p>No recent courses found.</p>;
  }

  return (
    <div className="coursescard">
      {courses.map((course, index) => (
        <div className="chapter-card" key={index} onClick={() => onCardClick(course)}>
          {!showDetails && (
            <>
              <h3>
                {course.subjectName}
              </h3>
              <p>{course.chapterName}</p>              
            </>
          )}
          {showDetails && (
            <>
              <h3>
                {course.subjectName}
              </h3>
              <p>{course.chapterName}</p>              
              <p>
                <strong>Last Opened:</strong>{" "}
                {new Date(course.lastOpened).toLocaleString()}
              </p>
              <p>
                <strong>Progress:</strong> {course.progress.completed}/
                {course.progress.total}
              </p>
            </>
          )}
        </div>
      ))}
    </div>
  );
};

export default CourseCard;
