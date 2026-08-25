import React, { useState } from "react";
import API from "./services/api";

import "./App.css";

import Login from "./components/Login";
import Register from "./components/Register";
import Dashboard from "./components/Dashboard";
import ReportUpload from "./components/ReportUpload";

// ============================================================
// MEDICAL AI AGENT COMPONENT
// ============================================================

function MedicalAgent({ onBack, onLogout }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // ----------------------------------------------------------
  // ASK AI
  // ----------------------------------------------------------

  const handleAsk = async () => {
    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    setLoading(true);
    setError("");
    setAnswer("");

    try {
      console.log("=================================");
      console.log("SENDING QUESTION");
      console.log(question);
      console.log("=================================");

      /*
       * IMPORTANT:
       *
       * Your backend endpoint is:
       *
       * POST /agent/chat
       *
       */

      const response = await API.post("/agent/chat", {
        question: question.trim(),
      });

      console.log("=================================");
      console.log("FULL BACKEND RESPONSE");
      console.log(response.data);
      console.log("=================================");

      const data = response.data;

      let answerText = "";

      // ======================================================
      // CASE 1
      // Backend returns:
      //
      // {
      //   "answer": "some text"
      // }
      // ======================================================

      if (typeof data?.answer === "string") {
        answerText = data.answer;
      }

      // ======================================================
      // CASE 2
      // Backend returns:
      //
      // {
      //   "response": "some text"
      // }
      // ======================================================
      else if (typeof data?.response === "string") {
        answerText = data.response;
      }

      // ======================================================
      // CASE 3
      // Backend returns:
      //
      // {
      //   "message": "some text"
      // }
      // ======================================================
      else if (typeof data?.message === "string") {
        answerText = data.message;
      }

      // ======================================================
      // CASE 4
      //
      // {
      //   "text": "some text"
      // }
      // ======================================================
      else if (typeof data?.text === "string") {
        answerText = data.text;
      }

      // ======================================================
      // CASE 5
      //
      // {
      //   "answer": {
      //      "type": "...",
      //      "text": "...",
      //      "extras": {}
      //   }
      // }
      //
      // THIS IS THE ERROR YOU WERE GETTING.
      // ======================================================
      else if (data?.answer && typeof data.answer === "object") {
        if (typeof data.answer.text === "string") {
          answerText = data.answer.text;
        } else if (typeof data.answer.content === "string") {
          answerText = data.answer.content;
        } else {
          answerText = JSON.stringify(data.answer, null, 2);
        }
      }

      // ======================================================
      // CASE 6
      //
      // {
      //   "response": {
      //      "type": "...",
      //      "text": "..."
      //   }
      // }
      // ======================================================
      else if (data?.response && typeof data.response === "object") {
        if (typeof data.response.text === "string") {
          answerText = data.response.text;
        } else if (typeof data.response.content === "string") {
          answerText = data.response.content;
        } else {
          answerText = JSON.stringify(data.response, null, 2);
        }
      }

      // ======================================================
      // CASE 7
      //
      // Direct string response
      // ======================================================
      else if (typeof data === "string") {
        answerText = data;
      }

      // ======================================================
      // FALLBACK
      // ======================================================
      else {
        answerText = JSON.stringify(data, null, 2);
      }

      console.log("FINAL AI ANSWER:");
      console.log(answerText);

      setAnswer(String(answerText));
    } catch (err) {
      console.error("=================================");

      console.error("AI REQUEST ERROR");

      console.error(err);

      console.error("=================================");

      let errorMessage = "Unable to connect to Medical AI.";

      if (err?.response?.data?.detail) {
        errorMessage =
          typeof err.response.data.detail === "string"
            ? err.response.data.detail
            : JSON.stringify(err.response.data.detail);
      } else if (err?.response?.data?.message) {
        errorMessage =
          typeof err.response.data.message === "string"
            ? err.response.data.message
            : JSON.stringify(err.response.data.message);
      } else if (err?.response?.data?.error) {
        errorMessage =
          typeof err.response.data.error === "string"
            ? err.response.data.error
            : JSON.stringify(err.response.data.error);
      } else if (err.message) {
        errorMessage = err.message;
      }

      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // ==========================================================
  // KEYBOARD
  // ==========================================================

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();

      handleAsk();
    }
  };

  // ==========================================================
  // CLEAR
  // ==========================================================

  const clearChat = () => {
    setQuestion("");
    setAnswer("");
    setError("");
  };

  // ==========================================================
  // EXAMPLE QUESTION
  // ==========================================================

  const askExample = (text) => {
    setQuestion(text);

    setAnswer("");

    setError("");
  };

  // ==========================================================
  // UI
  // ==========================================================

  return (
    <div className="agent-page">
      {/* =====================================================
          TOP BAR
      ====================================================== */}

      <div className="agent-topbar">
        <button className="agent-back-button" onClick={onBack}>
          ← Back
        </button>

        <button className="agent-logout-button" onClick={onLogout}>
          Logout
        </button>
      </div>

      {/* =====================================================
          MAIN CONTAINER
      ====================================================== */}

      <div className="agent-container">
        {/* ===================================================
            HEADER
        ==================================================== */}

        <div className="agent-header">
          <div className="agent-icon">🤖</div>

          <div>
            <h1>Medical AI Agent</h1>

            <p>Ask questions about your medications and medical reports.</p>
          </div>
        </div>

        {/* ===================================================
            MAIN CARD
        ==================================================== */}

        <div className="agent-card">
          <h2>Ask your medical AI</h2>

          <p className="agent-description">
            Get general information about medicines, dosage, medical reports,
            and health-related questions.
          </p>

          {/* =================================================
              QUESTION INPUT
          ================================================== */}

          <textarea
            className="agent-textarea"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={"Example: Tell me about paracetamol"}
            disabled={loading}
          />

          {/* =================================================
              BUTTONS
          ================================================== */}

          <div className="agent-buttons">
            <button
              className="agent-ask-button"
              onClick={handleAsk}
              disabled={loading || !question.trim()}
            >
              {loading ? "⏳ Thinking..." : "🤖 Ask AI"}
            </button>

            {(question || answer || error) && (
              <button className="agent-clear-button" onClick={clearChat}>
                Clear
              </button>
            )}
          </div>

          {/* =================================================
              LOADING
          ================================================== */}

          {loading && (
            <div className="agent-loading">
              <div className="agent-loading-icon">🧠</div>

              <h3>Medical AI is thinking...</h3>

              <p>Processing your question.</p>
            </div>
          )}

          {/* =================================================
              ERROR
          ================================================== */}

          {error && !loading && (
            <div className="agent-error">
              <div className="agent-error-title">
                ⚠️ Unable to get AI response
              </div>

              <div className="agent-error-message">{error}</div>
            </div>
          )}

          {/* =================================================
              AI ANSWER
          ================================================== */}

          {answer && !loading && (
            <div className="agent-answer">
              <div className="agent-answer-header">
                <div>
                  <span className="agent-answer-icon">🤖</span>

                  <strong>Medical AI</strong>
                </div>

                <span className="agent-online">● AI Response</span>
              </div>

              <div className="agent-answer-content">{String(answer)}</div>
            </div>
          )}

          {/* =================================================
              EXAMPLES
          ================================================== */}

          {!loading && !answer && !error && (
            <div className="agent-examples">
              <div className="agent-example-icon">🩺</div>

              <h3>Ask me anything</h3>

              <p>Try one of these questions:</p>

              <button onClick={() => askExample("Tell me about paracetamol")}>
                💊 Tell me about paracetamol
              </button>

              <button
                onClick={() => askExample("What is amoxicillin used for?")}
              >
                💊 What is amoxicillin used for?
              </button>

              <button
                onClick={() =>
                  askExample("What should I know about medication dosage?")
                }
              >
                📋 Explain medication dosage
              </button>

              <button
                onClick={() =>
                  askExample(
                    "What information can you extract from my medical report?",
                  )
                }
              >
                📄 Explain my medical report
              </button>
            </div>
          )}
        </div>

        {/* ===================================================
            DISCLAIMER
        ==================================================== */}

        <div className="agent-disclaimer">
          <strong>⚕️ Medical information disclaimer</strong>

          <p>
            This AI provides general medical information and is not a substitute
            for professional medical advice, diagnosis, or treatment. Always
            consult a qualified healthcare professional for medical decisions.
          </p>
        </div>
      </div>
    </div>
  );
}

// ============================================================
// MAIN APP
// ============================================================

function App() {
  const [page, setPage] = useState("dashboard");

  // ----------------------------------------------------------
  // LOGIN
  // ----------------------------------------------------------

  const handleLogin = () => {
    setPage("dashboard");
  };

  // ----------------------------------------------------------
  // REGISTER
  // ----------------------------------------------------------

  const handleRegister = () => {
    setPage("login");
  };

  // ----------------------------------------------------------
  // LOGOUT
  // ----------------------------------------------------------

  const handleLogout = () => {
    localStorage.removeItem("token");

    localStorage.removeItem("access_token");

    localStorage.removeItem("refresh_token");

    setPage("login");
  };

  // ----------------------------------------------------------
  // PAGE ROUTING
  // ----------------------------------------------------------

  if (page === "login") {
    return (
      <Login onLogin={handleLogin} onRegister={() => setPage("register")} />
    );
  }

  if (page === "register") {
    return (
      <Register onRegister={handleRegister} onLogin={() => setPage("login")} />
    );
  }

  if (page === "reports") {
    return <ReportUpload onBack={() => setPage("dashboard")} />;
  }

  if (page === "agent") {
    return (
      <MedicalAgent
        onBack={() => setPage("dashboard")}
        onLogout={handleLogout}
      />
    );
  }

  // ----------------------------------------------------------
  // DASHBOARD
  // ----------------------------------------------------------

  return (
    <div>
      <Dashboard
        onLogout={handleLogout}
        onAgent={() => setPage("agent")}
        onReports={() => setPage("reports")}
      />
    </div>
  );
}

export default App;
