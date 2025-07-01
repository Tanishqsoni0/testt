import "./navbar.css";
import { Link } from "react-router-dom";

const Navbar = () => {
  return (
    <div className="nav-bar">
      <p>KyoiVue</p>
      <div className="profile-icon">
        <Link to="/home">
          <img src="./home.png" alt="img" />
        </Link>
        <Link to="/profile">
          <img src="./profile.png" alt="img" />
        </Link>
      </div>
    </div>
  );
};

export default Navbar;
