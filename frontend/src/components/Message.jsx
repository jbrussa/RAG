import React from "react";
import ReactMarkdown from "react-markdown";

// Un mensaje del chat. Las respuestas del asistente se muestran con formato
// Markdown (listas, negritas). ReactMarkdown NO interpreta HTML crudo, así que
// aunque el modelo devolviera un <script>, no se ejecutaría.
const Message = ({ role, text, sources = [], error = false }) => {
  if (role === "user") {
    return (
      <div className="message message-user">
        <div className="bubble">{text}</div>
      </div>
    );
  }

  return (
    <div className={`message message-assistant ${error ? "message-error" : ""}`}>
      <div className="avatar" aria-hidden="true">
        AI
      </div>
      <div className="bubble">
        <div className="markdown">
          <ReactMarkdown>{text}</ReactMarkdown>
        </div>
        {sources.length > 0 && (
          <div className="sources">
            <span className="sources-label">Fuentes</span>
            {sources.map((s) => (
              <span
                key={s.source}
                className="source-chip"
                title={`${s.source} · relevancia ${Math.round(s.relevance * 100)}%`}
              >
                {s.title}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export const TypingIndicator = () => (
  <div className="message message-assistant" aria-label="El asistente está escribiendo">
    <div className="avatar" aria-hidden="true">
      AI
    </div>
    <div className="bubble typing">
      <span />
      <span />
      <span />
    </div>
  </div>
);

export default Message;
