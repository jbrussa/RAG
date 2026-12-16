import React, { useEffect, useRef, useState } from "react";
import "../styles/Composer.css";

const MAX_CHARS = 1000; // mismo límite que el backend

// Caja de texto + botón de enviar. Enter envía; Shift+Enter hace salto de línea.
const Composer = ({ onSend, disabled = false, placeholder, autoFocus = false }) => {
  const [text, setText] = useState("");
  const textareaRef = useRef(null);

  // Crece con el texto (hasta un máximo definido en el CSS)
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${el.scrollHeight}px`;
  }, [text]);

  // Al terminar de responder, devolvemos el foco para seguir escribiendo
  useEffect(() => {
    if (!disabled && autoFocus) textareaRef.current?.focus();
  }, [disabled, autoFocus]);

  const submit = () => {
    if (disabled || !text.trim()) return;
    onSend(text);
    setText("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <form
      className="composer"
      onSubmit={(e) => {
        e.preventDefault();
        submit();
      }}
    >
      <label htmlFor="question" className="visually-hidden">
        Tu pregunta
      </label>
      <textarea
        id="question"
        ref={textareaRef}
        className="composer-input"
        rows={1}
        value={text}
        maxLength={MAX_CHARS}
        placeholder={placeholder}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        autoFocus={autoFocus}
      />
      <button
        type="submit"
        className="composer-send"
        disabled={disabled || !text.trim()}
        aria-label="Enviar pregunta"
      >
        <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
          <path d="M3.4 20.4 21 12 3.4 3.6 3.4 10l12.6 2-12.6 2z" fill="currentColor" />
        </svg>
      </button>
    </form>
  );
};

export default Composer;
