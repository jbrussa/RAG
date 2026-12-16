import React from "react";
import background from "../assets/background.mp4";
import "../styles/Section.css";

// Fondo de video a pantalla completa con el contenido encima.
const Section = ({ children }) => {
  return (
    <div className="section">
      <video
        src={background}
        autoPlay
        loop
        muted
        playsInline
        className="background-video"
        aria-hidden="true"
      />
      <div className="content">{children}</div>
    </div>
  );
};

export default Section;
