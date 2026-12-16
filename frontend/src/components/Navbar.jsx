import React from "react";
import "../styles/Navbar.css";
import logo from "../assets/logo.webp";

const Navbar = () => {
  return (
    <nav className="navbar">
      <img className="logo" src={logo} alt="Pyplan" />
      <button type="button" className="contact-button">
        Contact Us
      </button>
    </nav>
  );
};

export default Navbar;
