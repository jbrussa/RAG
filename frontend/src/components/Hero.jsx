import React, { useEffect, useState } from "react";
import Composer from "./Composer.jsx";
import "../styles/Hero.css";

// Pantalla inicial: qué es el asistente, preguntas de ejemplo y la caja de texto.
const Hero = ({ suggestions, onSend }) => {
  const [show, setShow] = useState(false);

  // Activa la animación de entrada después del primer render
  useEffect(() => {
    const timer = setTimeout(() => setShow(true), 100);
    return () => clearTimeout(timer);
  }, []);

  return (
    <section className={`hero ${show ? "show" : ""}`}>
      <span className="hero-badge">Asistente con IA</span>
      <h1 className="hero-title">Empowering Humanity Through AI</h1>
      <p className="hero-subtitle">
        Preguntá lo que quieras sobre Pyplan. Las respuestas se generan a partir de
        la documentación oficial, con las fuentes de cada una.
      </p>

      <div className="hero-composer">
        <Composer onSend={onSend} placeholder="Escribí tu pregunta..." autoFocus />
      </div>

      <div className="hero-suggestions">
        {suggestions.map((s) => (
          <button key={s} type="button" className="chip" onClick={() => onSend(s)}>
            {s}
          </button>
        ))}
      </div>
    </section>
  );
};

export default Hero;
