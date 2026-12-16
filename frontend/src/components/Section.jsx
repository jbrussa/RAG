import React from "react";
import "../styles/Section.css";

// Contenedor de pantalla completa con fondo decorativo hecho solo con CSS
// (degradados + trama de puntos): pesa casi nada y carga al instante.
const Section = ({ children }) => {
  return (
    <div className="section">
      <div className="background" aria-hidden="true">
        <div className="blob blob-1" />
        <div className="blob blob-2" />
        <div className="blob blob-3" />
        <div className="dots" />
      </div>
      <div className="content">{children}</div>
    </div>
  );
};

export default Section;
