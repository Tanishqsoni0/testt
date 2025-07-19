import "./navbar.css";
import { Link } from "react-router-dom";
import { useState } from "react";

const Navbar = () => {
  const [showDropdown, setShowDropdown] = useState(false);

  return (
    <div className="nav-bar">
      <p>KyoiVue</p>
      <div className="profile-icon">
        <Link to="/home">
          <img src="./home.png" alt="img" />
        </Link>
        <div
          className="dropdown-wrapper"
          onMouseEnter={() => setShowDropdown(true)}
          onMouseLeave={() => setShowDropdown(false)}
        >
          <img
            src="./book.png"
            alt="courses"
            className="dropdown-icon"
            onClick={() => setShowDropdown(!showDropdown)}
          />

          {showDropdown && (
            <div className="dropdown-menu">
              <Link to="/public-courses" className="dropdown-link">Public</Link>
              <Link to="/private-courses" className="dropdown-link">Private</Link>
            </div>
          )}
        </div>
        <Link to="/profile">
          <img src="./profile.png" alt="img" />
        </Link>
      </div>
    </div>
  );
};

export default Navbar;
