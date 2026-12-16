import React, { useEffect, useRef } from "react";
import Composer from "./Composer.jsx";
import Message, { TypingIndicator } from "./Message.jsx";
import "../styles/ChatWindow.css";

const ChatWindow = ({ messages, thinking, onSend, onReset }) => {
  const endRef = useRef(null);

  // Scroll al último mensaje cuando llega uno nuevo
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, thinking]);

  return (
    <section className="chat-window" aria-label="Chat con el asistente">
      <header className="chat-header">
        <div>
          <h2 className="chat-title">Asistente Pyplan</h2>
          <p className="chat-status">
            <span className="status-dot" /> Responde con la documentación oficial
          </p>
        </div>
        <button type="button" className="ghost-button" onClick={onReset} disabled={thinking}>
          Nueva conversación
        </button>
      </header>

      {/* aria-live: los lectores de pantalla anuncian los mensajes nuevos */}
      <div className="chat-messages" aria-live="polite">
        {messages.map((m, i) => (
          <Message key={i} {...m} />
        ))}
        {thinking && <TypingIndicator />}
        <div ref={endRef} />
      </div>

      <footer className="chat-footer">
        <Composer
          onSend={onSend}
          disabled={thinking}
          placeholder={thinking ? "Esperando respuesta..." : "Escribí otra pregunta..."}
          autoFocus
        />
        <p className="disclaimer">
          Las respuestas se generan con IA y pueden contener errores. Demo limitada a 10
          preguntas por día.
        </p>
      </footer>
    </section>
  );
};

export default ChatWindow;
