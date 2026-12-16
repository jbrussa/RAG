import "./App.css";
import React, { useCallback, useEffect, useState } from "react";
import Section from "./components/Section.jsx";
import Navbar from "./components/Navbar.jsx";
import Hero from "./components/Hero.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import { askQuestion, createSession } from "./api.js";

// Preguntas de ejemplo: le muestran al visitante qué puede preguntar.
const SUGGESTIONS = [
  "¿Qué es Pyplan?",
  "¿Para qué áreas de una empresa sirve?",
  "¿Qué casos de éxito tienen?",
];

function App() {
  const [sessionId, setSessionId] = useState(null);
  // Cada mensaje: { role: "user" | "assistant", text, sources?, error? }
  const [messages, setMessages] = useState([]);
  const [thinking, setThinking] = useState(false);

  const startSession = useCallback(async () => {
    try {
      const id = await createSession();
      setSessionId(id);
      return id;
    } catch (error) {
      console.error(error);
      return null;
    }
  }, []);

  // Pedimos una sesión al cargar la página
  useEffect(() => {
    startSession();
  }, [startSession]);

  const addMessage = (message) => setMessages((prev) => [...prev, message]);

  const sendMessage = async (rawQuestion) => {
    const question = rawQuestion.trim();
    if (!question || thinking) return; // no mandar vacías ni dos a la vez

    addMessage({ role: "user", text: question });
    setThinking(true);
    try {
      let id = sessionId || (await startSession());
      let data;
      try {
        data = await askQuestion(id, question);
      } catch (error) {
        // Sesión vencida: pedimos una nueva y reintentamos UNA vez, sin
        // molestar al usuario (se pierde el historial, pero sigue chateando).
        if (error.status !== 401) throw error;
        id = await startSession();
        data = await askQuestion(id, question);
      }
      addMessage({ role: "assistant", text: data.answer, sources: data.sources });
    } catch (error) {
      addMessage({ role: "assistant", text: error.message, error: true });
    } finally {
      setThinking(false);
    }
  };

  const resetConversation = () => {
    setMessages([]);
    startSession(); // sesión nueva = historial nuevo en el backend
  };

  const started = messages.length > 0;

  return (
    <div className="App">
      <Section>
        <Navbar />
        <main className="main">
          {started ? (
            <ChatWindow
              messages={messages}
              thinking={thinking}
              onSend={sendMessage}
              onReset={resetConversation}
            />
          ) : (
            <Hero suggestions={SUGGESTIONS} onSend={sendMessage} />
          )}
        </main>
      </Section>
    </div>
  );
}

export default App;
