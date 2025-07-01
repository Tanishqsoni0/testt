import "./login.css";
import { Link } from 'react-router-dom';
import { toast } from "react-toastify";
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const Login = () => {

  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const { email, password } = Object.fromEntries(formData);
    console.log("Logging in:", email, password);
    try {
      const res = await axios.post("http://localhost:8000/login", {
        email,
        password
      });

      toast.success("Login successful!");

      // Save token and user info (optional)
      localStorage.setItem("token", res.data.idToken);
      localStorage.setItem("user", JSON.stringify(res.data));

      // Redirect after login
      navigate("/home");
    } 
    catch (err) {
      console.error(err);
      toast.error(err?.response?.data?.detail || "Login failed");
    }
  };
  return (
    <div className="login-page">
          <div className="login">
            <p className="heading">Welcome back</p>
            <form className="login-form" onSubmit={handleLogin}>
              <input
                className="email"
                type="text"
                placeholder="Email"
                name="email"
                required
              />
              <input
                className="password"
                type="password"
                placeholder="Password"
                name="password"
                required
              />
              <button className="signin" type="submit">Sign In</button>
              <p className="text">
                Don't Have an Account.
                <br />
                <Link className="register-link" to="/register">
                  Register here
                </Link>
              </p>
            </form>
          </div>
        </div> 
  );
}
export default Login;

