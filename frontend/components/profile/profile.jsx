import "./profile.css";
import Navbar from "../navbar/navbar";
import React, { useEffect, useState } from "react";

const Profile = () => {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [editingField, setEditingField] = useState(null);
  const [editValue, setEditValue] = useState("");
  const [showPasswordChange, setShowPasswordChange] = useState(false);

  useEffect(() => {
    const user = JSON.parse(localStorage.getItem("user"));
    const token = localStorage.getItem("token");
    console.log(user.uid);
    if (!user || !token) {
      setLoading(false);
      return;
    }

    const fetchProfile = async () => {
      try {
        const res = await fetch("http://localhost:8000/profile", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (!res.ok) {
          throw new Error("Failed to fetch profile");
        }

        const data = await res.json();
        setProfile(data);
      } catch (err) {
        console.error("Error fetching profile:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    window.location.href = "/login";
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const currentPassword = formData.get("currentPassword");
    const newPassword = formData.get("newPassword");
    const token = localStorage.getItem("token");

    try {
      const res = await fetch("http://localhost:8000/change-password", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword,
        }),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail);
      }

      alert("Password changed successfully");
    } catch (err) {
      alert(err.message);
    }
  };

  const startEditing = (fieldName) => {
    setEditingField(fieldName);
    setEditValue(profile[fieldName]);
  };

  const saveEdit = async () => {
    if (!editingField) return;

    try {
      const token = localStorage.getItem("token");

      const res = await fetch("http://localhost:8000/profile", {
        method: "PATCH",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          field: editingField,
          value: editValue,
        }),
      });

      if (!res.ok) throw new Error("Update failed");

      setProfile((prev) => ({
        ...prev,
        [editingField]: editValue,
      }));
      setEditingField(null);
    } catch (err) {
      console.error("Error updating field:", err);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      saveEdit();
    }
  };

  if (loading) return <p>Loading...</p>;
  if (!profile) return <p>Profile not found.</p>;

  return (
    <>
      <div className="profile-body">
        <Navbar />
        <div className="profile">
          <h1>Profile</h1>
          <div className="username-box">
            <div className="div1">
              <strong>Username</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "username" ? (
                <input
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                />
              ) : (
                profile.username
              )}
            </div>
            <div className="div3" onClick={() => startEditing("username")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="name-box">
            <div className="div1">
              <strong>Name</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "name" ? (
                <input
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                />
              ) : (
                profile.name
              )}
            </div>
            <div className="div3" onClick={() => startEditing("name")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="age-box">
            <div className="div1">
              <strong>Age</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "age" ? (
                <input
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                />
              ) : (
                profile.age
              )}
            </div>
            <div className="div3" onClick={() => startEditing("age")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="gender-box">
            <div className="div1">
              <strong>Gender</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "gender" ? (
                <select
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                >
                  <option value="He">He</option>
                  <option value="She">She</option>
                </select>
              ) : (
                profile.gender
              )}
            </div>
            <div className="div3" onClick={() => startEditing("gender")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="email-box">
            <div className="div1">
              <strong>Email</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "email" ? (
                <input
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                />
              ) : (
                profile.email
              )}
            </div>
            <div className="div3" onClick={() => startEditing("email")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="password-box">
            <div className="div1">
              <strong>Password</strong>{" "}
            </div>
            <div className="password-change">
              <div className="div2">
                {editingField === "password" ? (
                  <input
                    type="password"
                    value={editValue}
                    onChange={(e) => setEditValue(e.target.value)}
                    onBlur={saveEdit}
                    onKeyDown={handleKeyDown}
                    autoFocus
                    spellCheck={false}
                    autoCorrect="off"
                  />
                ) : (
                  "•".repeat(profile.password_length || 8)
                )}
              </div>
              {showPasswordChange && (
                <form
                  onSubmit={handleChangePassword}
                  className="password-change-form"
                >
                  <input
                    type="password"
                    name="currentPassword"
                    placeholder="Current password"
                    required
                  />
                  <input
                    type="password"
                    name="newPassword"
                    placeholder="New password"
                    required
                  />
                  <button className="update-password" type="submit">
                    Update Password
                  </button>
                </form>
              )}
            </div>
            <div
              className="div3"
              onClick={() => setShowPasswordChange(!showPasswordChange)}
            >
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="hobbies-box">
            <div className="div1">
              <strong>Hobbies</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "hobbies" ? (
                <input
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                />
              ) : (
                <>
                  {Array.isArray(profile.hobbies)
                    ? profile.hobbies.join(", ")
                    : profile.hobbies || "None"}
                </>
              )}
            </div>
            <div className="div3" onClick={() => startEditing("hobbies")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <div className="favshow-box">
            <div className="div1">
              <strong>Fav Show</strong>{" "}
            </div>
            <div className="div2">
              {editingField === "favshow" ? (
                <input
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onBlur={saveEdit}
                  onKeyDown={handleKeyDown}
                  autoFocus
                  spellCheck={false}
                  autoCorrect="off"
                />
              ) : (
                profile.favshow
              )}
            </div>
            <div className="div3" onClick={() => startEditing("favshow")}>
              <img src="./edit.png" alt="edit" />
            </div>
          </div>
          <button className="logout" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </>
  );
};

export default Profile;
