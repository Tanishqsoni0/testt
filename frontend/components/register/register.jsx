import "./register.css";
import { Link } from "react-router-dom";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";

const Register = () => {
  const [formData, setFormData] = useState({
    name: "",
    username: "",
    age: "",
    gender: "",
    email: "",
    password: "",
    hobbies: "",
    favshow: "",
    pedagogy: "Learns best through examples and visual analogies. Needs brief, focused content and reinforcement questions.",
  });

  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleRegister = async (e) => {
    e.preventDefault();

    try {
      const res = await fetch("http://localhost:8000/register", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: formData.name,
          username: formData.username,          
          age: parseInt(formData.age),
          gender: formData.gender,
          email: formData.email,
          password: formData.password,
          hobbies: formData.hobbies.split(", ").map((h) => h.trim()),
          favshow: formData.favshow,
          pedagogy: formData.pedagogy,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Registration failed");
      }

      toast.success("Registration successful!");
      navigate("/home");
    } catch (err) {
      toast.error(err.message);
    }
  };

  return (
    <div className="register-body">
      <div className="register-page">
        <div className="register">
          <p className="heading">Create an Account</p>
          <form className="register-form" onSubmit={handleRegister}>
            <input
              className="name"
              value={formData.name}
              onChange={handleChange}
              type="text"
              placeholder="Name"
              name="name"
              required
            />
            <input
              className="username"
              value={formData.username}
              onChange={handleChange}
              type="text"
              placeholder="Username"
              name="username"
              required
            />
            <input
              className="age"
              value={formData.age}
              onChange={handleChange}
              type="text"
              placeholder="Age"
              name="age"
              required
            />
            <select
              className="gender"
              value={formData.gender}
              onChange={handleChange}
              name="gender"
              required
            >
              <option value="" disabled hidden>
                Gender
              </option>
              <option value="He">He</option>
              <option value="She">She</option>
            </select>
            <input
              className="hobbies"
              value={formData.hobbies}
              onChange={handleChange}
              type="text"
              placeholder="Hobbies"
              name="hobbies"
              required
            />
            <input
              className="favshow"
              value={formData.favshow}
              onChange={handleChange}
              type="text"
              placeholder="Favorite Show"
              name="favshow"
              required
            />
            <input
              className="email"
              value={formData.email}
              onChange={handleChange}
              type="text"
              placeholder="Email"
              name="email"
              required
            />
            <input
              className="password"
              value={formData.password}
              onChange={handleChange}
              type="password"
              placeholder="Password"
              name="password"
              required
            />
            <button className="signup">Sign Up</button>
            <p className="text1">
              Already Have an Account.
              <br />
              <Link className="login-link" to="/login">
                Login here
              </Link>
            </p>
          </form>
        </div>
      </div>
    </div>
  );
};
export default Register;
