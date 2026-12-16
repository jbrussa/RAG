// Comunicación con el backend. La interfaz (componentes) no sabe de URLs,
// headers ni sesiones: solo llama a estas funciones.

// En desarrollo usa el backend local; en producción se define REACT_APP_API_URL.
const API_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export async function createSession() {
  const response = await fetch(`${API_URL}/session`, { method: "POST" });
  if (!response.ok) throw new ApiError("No se pudo iniciar la sesión.", response.status);
  const data = await response.json();
  return data.id;
}

// Devuelve { answer, sources }. Lanza ApiError con un mensaje legible si falla.
export async function askQuestion(sessionId, question) {
  let response;
  try {
    response = await fetch(`${API_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Session-Id": sessionId },
      body: JSON.stringify({ question }),
    });
  } catch {
    throw new ApiError("No se pudo conectar con el servidor. Probá de nuevo en un momento.", 0);
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : "No se pudo procesar la pregunta.";
    throw new ApiError(detail, response.status);
  }
  return data;
}
