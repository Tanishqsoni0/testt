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
  const [teachingStep, setTeachingStep] = useState(null);
  const [topicData, setTopicData] = useState(null);
  const [selectedOption, setSelectedOption] = useState(null);
  const [userReason, setUserReason] = useState("");
  const [llmFeedback, setLlmFeedback] = useState(null);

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
        console.log("Output:\n", data.llm_output);
        setTopicData(data.llm_output);
        setTeachingStep(0);
      } else {
        toast.error(data.detail || "Failed to generate prompt");
      }
    } catch (err) {
      toast.error("Something went wrong");
    }
  };

  const handleSubmitReason = async () => {
    if (!userReason.trim()) return;

    try {
      const response = await fetch("http://localhost:8000/llm-feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          uid: userUID,
          courseId: courseId,
          topicIndex: currentTopicIndex,
          question: topicData.mcq.question,
          selectedOption,
          correctAnswer: topicData.mcq.correct_answer,
          userReason,
        }),
      });

      const data = await response.json();
      setLlmFeedback(data.explanation);
    } catch (error) {
      console.error("Error getting LLM feedback:", error);
    }
  };

  const handleLLMFeedback = async () => {
    try {

      const pedagogyRef = doc(db, "users", userUID);
      const pedSnap = await getDoc(pedagogyRef);
      const currentPedagogy = pedSnap.exists() ? pedSnap.data().pedagogy : "";

      const response = await fetch("http://localhost:8000/update-pedagogy", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          currentPedagogy: currentPedagogy,
          uid: userUID,
          userReason,
        }),
      });

      const data = await response.json();
      setLlmFeedback(data.explanation);
    } catch (error) {
      console.error("Error getting LLM feedback:", error);
    }

    const nextIndex = currentTopicIndex + 1;
    if (nextIndex < topics.length) {
      setCurrentTopicIndex(nextIndex);
      setTeachingStep(null);
      setTopicData(null);
      setSelectedOption(null);
    } else {
      toast.success("🎉 You've completed all topics!");
      setTeachingStep(null);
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
              onClick={() => {
                if (teachingStep === null) setCurrentTopicIndex(index);
              }}
              style={{ cursor: "pointer", padding: "5px 0" }}
            >
              {topicObj.name || `Topic ${index + 1}`}
            </li>
          ))}
        </ul>
      </div>

      <div className="content-area">
        {teachingStep !== null && topicData ? (
          <>
            {teachingStep === 0 && (
              <>
                <h2>Explanation</h2>
                <p>{topicData.explanation}</p>
              </>
            )}

            {teachingStep === 1 && (
              <>
                <h2>Example</h2>
                <p>{topicData.example}</p>
              </>
            )}

            {teachingStep === 2 && (
              <>
                <h2>MCQ</h2>
                <p>{topicData.mcq.question}</p>
                <ul className="mcq-options">
                  {topicData.mcq.options.map((opt, i) => (
                    <li
                      key={i}
                      className={`mcq-option ${
                        selectedOption === opt ? "selected" : ""
                      }`}
                      onClick={() => setSelectedOption(opt)}
                    >
                      {opt}
                    </li>
                  ))}
                </ul>

                {selectedOption && (
                  <p>
                    {selectedOption === topicData.mcq.correct_answer
                      ? "✅ Correct!"
                      : `❌ Wrong! Correct: ${topicData.mcq.correct_answer}`}
                  </p>
                )}
                {selectedOption === topicData.mcq.correct_answer && (
                  <button
                    onClick={() => {
                      const nextIndex = currentTopicIndex + 1;
                      if (nextIndex < topics.length) {
                        setCurrentTopicIndex(nextIndex);
                        setTeachingStep(null);
                        setTopicData(null);
                        setSelectedOption(null);
                        // setTimeout(() => {
                        //   handleStartTopic();
                        // }, 100);
                      } else {
                        toast.success("🎉 You've completed all topics!");
                        setTeachingStep(null);
                      }
                    }}
                  >
                    Next Topic
                  </button>
                )}
                {selectedOption &&
                  selectedOption !== topicData.mcq.correct_answer && (
                    <div className="wrong-answer-feedback">
                      <label>
                        Why did you choose this answer?
                        <textarea
                          value={userReason}
                          onChange={(e) => setUserReason(e.target.value)}
                          placeholder="Explain your reasoning..."
                        />
                      </label>
                      <button onClick={handleSubmitReason}>
                        Submit Explanation
                      </button>
                      {llmFeedback && (
                        <>
                          <div className="llm-explanation">
                            <h4>LLM Explanation:</h4>
                            <p>{llmFeedback}</p>
                          </div>
                          <button
                            onClick={handleLLMFeedback}
                          >
                            Next Topic
                          </button>
                        </>
                      )}
                    </div>
                  )}
              </>
            )}

            {teachingStep < 2 && (
              <button onClick={() => setTeachingStep(teachingStep + 1)}>
                Next
              </button>
            )}
          </>
        ) : topics.length > 0 ? (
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
