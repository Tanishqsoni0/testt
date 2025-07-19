import React, { useState } from "react";
import Navbar from "../navbar/navbar";
import NewCourses from "../courserelated/new_courses";
import "./public_courses.css";

const PrivateCourses = () => {
  const [searchText, setSearchText] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    pdf: null,
    topicName: "",
    classNum: "",
    subject: "",
    madeBy: "",
  });

  const handleInputChange = (e) => {
    const { name, value, files } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: files ? files[0] : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const subjectToUse =
      formData.subject === "Others" ? formData.customSubject : formData.subject;

    if (
    !formData.pdf ||
    !formData.topicName ||  
    !subjectToUse ||
    !formData.madeBy
  ) {
    alert("Please fill all fields");
    return;
  }
    const data = new FormData();
    data.append("pdf", formData.pdf);
    data.append("topicName", formData.topicName);
    data.append("subject", subjectToUse);
    data.append("madeBy", formData.madeBy);

    try {
      const res = await fetch("http://localhost:8000/api/upload_course", {
        method: "POST",
        headers: {
          Authorization: "Bearer " + localStorage.getItem("token"), 
        },
        body: data,
      });

      const result = await res.json();
      if (res.ok) {
        alert("✅ Course uploaded successfully!");
        setShowForm(false);
        setFormData({
          pdf: null,
          topicName: "",
          subject: "",
          madeBy: "",
        });
      } else {
        alert("❌ Failed: " + result.detail);
      }
    } catch (error) {
      alert("❌ Error uploading: " + error.message);
    }
  };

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
            <button
              className="create-course"
              onClick={() => setShowForm(!showForm)}
            >
              Create a new course
            </button>
          </div>
          {showForm && (
            <form className="upload-form" onSubmit={handleSubmit}>
              <label>
                Upload PDF:
                <input
                  type="file"
                  name="pdf"
                  accept="application/pdf"
                  onChange={handleInputChange}
                  required
                />
              </label>

              <label>
                Topic Name:
                <input
                  type="text"
                  name="topicName"
                  value={formData.topicName}
                  onChange={handleInputChange}
                  required
                />
              </label>

              <label>
                Subject:
                <select
                  name="subject"
                  value={formData.subject}
                  onChange={handleInputChange}
                  required
                >
                  <option value="" disabled hidden>Select a subject</option>
                  <option value="Science">Science</option>
                  <option value="Maths">Maths</option>
                  <option value="English">English</option>
                  <option value="Social Science">Social Science</option>
                  <option value="Hindi">Hindi</option>
                  <option value="Others">Others</option>
                </select>
              </label>

              {formData.subject === "Others" && (
                <label>
                  Custom Subject Name:
                  <input
                    type="text"
                    name="customSubject"
                    value={formData.customSubject || ""}
                    onChange={handleInputChange}
                    required
                  />
                </label>
              )}

              <label>
                Made By:
                <input
                  type="text"
                  name="madeBy"
                  value={formData.madeBy}
                  onChange={handleInputChange}
                  required
                />
              </label>

              <button type="submit">Upload Course</button>
            </form>
          )}
          <div className="course-cards">
            <NewCourses searchText={searchText} visibility="private" showclass={false}/>
          </div>
        </div>
      </div>
    </>
  );
};

export default PrivateCourses;
