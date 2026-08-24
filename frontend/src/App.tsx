import { useState } from "react";
import { api } from "./services/api";

function App() {
  const [prompt, setPrompt] = useState("");
  const [messages, setMessages] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  async function sendMessage() {
    if (!prompt.trim()) return;

    setLoading(true);

    try {
      const response = await api.post("/chat", {
        prompt: prompt,
      });

      setMessages((prev) => [
        ...prev,
        "🧑 " + prompt,
        "🤖 " + response.data.response,
      ]);

      setPrompt("");
    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev,
        "❌ Не удалось подключиться к серверу",
      ]);
    }

    setLoading(false);
  }

  return (
    <div
      style={{
        maxWidth: "1100px",
        margin: "30px auto",
        padding: "20px",
        fontFamily: "Arial, sans-serif",
      }}
    >
      <h1>QIP</h1>

      <hr />

      <div
        style={{
          border: "1px solid #ccc",
          borderRadius: "12px",
          height: "500px",
          padding: "20px",
          overflowY: "auto",
          marginBottom: "20px",
        }}
      >
        {messages.length === 0 ? (
          <p>Добро пожаловать в QIP 👋</p>
        ) : (
          messages.map((msg, index) => (
            <p key={index} style={{ marginBottom: "12px" }}>
              {msg}
            </p>
          ))
        )}
      </div>

      <textarea
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        placeholder="Введите сообщение..."
        style={{
          width: "100%",
          height: "120px",
          padding: "12px",
          fontSize: "16px",
          borderRadius: "10px",
        }}
      />

      <div
        style={{
          marginTop: "20px",
          textAlign: "right",
        }}
      >
        <button
          onClick={sendMessage}
          disabled={loading}
          style={{
            padding: "12px 30px",
            fontSize: "16px",
            borderRadius: "10px",
            cursor: "pointer",
          }}
        >
          {loading ? "Отправка..." : "Отправить"}
        </button>
      </div>
    </div>
  );
}

export default App;