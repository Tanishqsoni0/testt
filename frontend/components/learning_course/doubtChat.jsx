import React, { useState, useEffect } from "react";
import "./doubtChat.css";
import { db } from "../../../firebase";
import { doc, getDoc, updateDoc, arrayUnion } from "firebase/firestore";

const DoubtChat = ({ userUID, courseId, topicIndex }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");

  if (!userUID || !courseId) {
    console.error(userUID,courseId,"Missing userUID or courseId while sending message");
    return;
  }

  // Fetch messages on load
  useEffect(() => {
    const fetchChat = async () => {
      const docRef = doc(db, "userCourseAccess", userUID);
      const snap = await getDoc(docRef);

      if (snap.exists()) {
        const data = snap.data();
        // const subjectKey = courseId;
        const subjectData = data[courseId];

        if (subjectData && subjectData.chatHistory) {
          setMessages(subjectData.chatHistory);
        } else {
          setMessages([]);
        }
      }
    };

    fetchChat();
  }, [userUID, courseId]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const messageData = {
      sender: "user",
      message: input,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, messageData]); // update local UI

    const docRef = doc(db, "userCourseAccess", userUID);
    // const subjectKey = `${subject}_${courseId}`;

    // Save user message
    await updateDoc(docRef, {
      [`${courseId}.chatHistory`]: arrayUnion(messageData),
    });

    setInput("");

    // Call LLM
    const res = await fetch("/api/ask-doubt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        courseId: courseId,
        topicIndex: topicIndex,
        question: input,
      }),
    });

    const data = await res.json();

    const botMessage = {
      sender: "llm",
      message: data.reply,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, botMessage]);

    // Save LLM response
    await updateDoc(docRef, {
      [`${courseId}.chatHistory`]: arrayUnion(botMessage),
    });
  };

  return (
    <div className="doubt-chat-wrapper">
      <button onClick={() => setIsOpen(!isOpen)} className="doubt-toggle-btn">
        {isOpen ? "Close Doubt" : "Ask Doubt"}
      </button>
      {isOpen && (
        <div className="doubt-chat-panel">
          <h3>Ask Your Doubt</h3>
          <div className="chat-history">
            {messages.map((msg, i) => (
              <div key={i} className={`chat-message ${msg.sender}`}>
                <span>{msg.message}</span>
              </div>
            ))}
          </div>
          <div className="chat-input">
            <input
              type="text"
              placeholder="Type your doubt..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            />
            <button onClick={sendMessage}>Send</button>
          </div>
        </div>
      )}
    </div>
  );
};

export default DoubtChat;
