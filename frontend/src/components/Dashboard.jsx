import { useEffect, useState } from "react";
import API from "../services/api";

function Dashboard() {
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");
  const [activeFeature, setActiveFeature] = useState("dashboard");

  const [medications, setMedications] = useState([]);
  const [medicationLoading, setMedicationLoading] = useState(false);
  const [medicationError, setMedicationError] = useState("");

  const [reminders, setReminders] = useState([]);
  const [reminderLoading, setReminderLoading] = useState(false);
  const [reminderError, setReminderError] = useState("");

  const [medicineName, setMedicineName] = useState("");
  const [pharmacyResults, setPharmacyResults] = useState([]);
  const [pharmacyLoading, setPharmacyLoading] = useState(false);
  const [pharmacyError, setPharmacyError] = useState("");

  const [question, setQuestion] = useState("");
  const [aiAnswer, setAiAnswer] = useState("");
  const [aiLoading, setAiLoading] = useState(false);
  const [aiError, setAiError] = useState("");

  // --------------------------------
  // Load user
  // --------------------------------

  useEffect(() => {
    getUser();
  }, []);

  const getUser = async () => {
    try {
      const response = await API.get("/users/me");
      setUser(response.data);
    } catch (err) {
      console.error(err);
      setError("Unable to load user.");
    }
  };

  // --------------------------------
  // Navigation
  // --------------------------------

  const openFeature = (feature) => {
    setError("");
    setActiveFeature(feature);

    if (feature === "medications") {
      getMedications();
    }

    if (feature === "reminders") {
      getReminders();
    }
  };

  const goBack = () => {
    setActiveFeature("dashboard");
  };

  // --------------------------------
  // MEDICATIONS
  // --------------------------------

  const getMedications = async () => {
    setMedicationLoading(true);
    setMedicationError("");

    try {
      const response = await API.get("/medications/");

      setMedications(response.data || []);
    } catch (err) {
      console.error("Medication error:", err);

      if (err.response?.status === 405) {
        setMedicationError(
          "Backend does not currently allow GET /medications.",
        );
      } else if (err.response?.status === 404) {
        setMedicationError("Medication endpoint was not found in the backend.");
      } else {
        setMedicationError(
          err.response?.data?.detail || "Unable to load medications.",
        );
      }
    } finally {
      setMedicationLoading(false);
    }
  };

  // --------------------------------
  // REMINDERS
  // --------------------------------

  const getReminders = async () => {
    setReminderLoading(true);
    setReminderError("");

    try {
      const response = await API.get("/reminders");

      setReminders(response.data || []);
    } catch (err) {
      console.error("Reminder error:", err);

      if (err.response?.status === 405) {
        setReminderError("Backend does not currently allow GET /reminders.");
      } else {
        setReminderError(
          err.response?.data?.detail || "Unable to load reminders.",
        );
      }
    } finally {
      setReminderLoading(false);
    }
  };

  // --------------------------------
  // PHARMACY
  // --------------------------------

  const searchPharmacy = async () => {
    if (!medicineName.trim()) {
      setPharmacyError("Please enter a medicine name.");
      return;
    }

    setPharmacyLoading(true);
    setPharmacyError("");
    setPharmacyResults([]);

    try {
      const response = await API.get("/pharmacy/search", {
        params: {
          medicine: medicineName,
        },
      });

      setPharmacyResults(response.data || []);
    } catch (err) {
      console.error("Pharmacy error:", err);

      setPharmacyError(
        err.response?.data?.detail || "Unable to search pharmacy.",
      );
    } finally {
      setPharmacyLoading(false);
    }
  };

  // --------------------------------
  // AI AGENT
  // --------------------------------

  const askAI = async () => {
    if (!question.trim()) {
      setAiError("Please enter a question.");
      return;
    }

    setAiLoading(true);
    setAiError("");
    setAiAnswer("");

    try {
      const response = await API.post("/agent/chat", {
        message: question,
      });

      setAiAnswer(
        response.data?.answer ||
          response.data?.response ||
          "No answer returned.",
      );
    } catch (err) {
      console.error("AI error:", err);

      setAiError(
        err.response?.data?.detail || "Unable to contact the AI agent.",
      );
    } finally {
      setAiLoading(false);
    }
  };

  // --------------------------------
  // MEDICATION PAGE
  // --------------------------------

  if (activeFeature === "medications") {
    return (
      <div className="dashboard">
        <button onClick={goBack}>← Back</button>

        <h1>💊 Medications</h1>

        <p>Medicines extracted from your uploaded medical reports.</p>

        {medicationLoading && (
          <div className="dashboard-card">
            <p>Loading medications...</p>
          </div>
        )}

        {medicationError && (
          <div className="dashboard-card">
            <p className="error">{medicationError}</p>

            <button onClick={getMedications}>Retry</button>
          </div>
        )}

        {!medicationLoading && !medicationError && medications.length === 0 && (
          <div className="dashboard-card">
            <h3>No medications found</h3>

            <p>Upload a medical report containing medication information.</p>
          </div>
        )}

        {medications.map((medication, index) => (
          <div className="dashboard-card" key={medication.id || index}>
            <h3>💊 {medication.name || "Unknown medicine"}</h3>

            {medication.strength && (
              <p>
                <strong>Strength:</strong> {medication.strength}
              </p>
            )}

            {medication.dose && (
              <p>
                <strong>Dose:</strong> {medication.dose}
              </p>
            )}

            {medication.frequency && (
              <p>
                <strong>Frequency:</strong> {medication.frequency}
              </p>
            )}

            {medication.duration && (
              <p>
                <strong>Duration:</strong> {medication.duration}
              </p>
            )}

            {medication.route && (
              <p>
                <strong>Route:</strong> {medication.route}
              </p>
            )}

            {medication.instructions && (
              <p>
                <strong>Instructions:</strong> {medication.instructions}
              </p>
            )}
          </div>
        ))}
      </div>
    );
  }

  // --------------------------------
  // REMINDERS PAGE
  // --------------------------------

  if (activeFeature === "reminders") {
    return (
      <div className="dashboard">
        <button onClick={goBack}>← Back</button>

        <h1>⏰ Medication Reminders</h1>

        <p>Your upcoming medication doses.</p>

        {reminderLoading && (
          <div className="dashboard-card">
            <p>Loading reminders...</p>
          </div>
        )}

        {reminderError && (
          <div className="dashboard-card">
            <p className="error">{reminderError}</p>

            <button onClick={getReminders}>Retry</button>
          </div>
        )}

        {!reminderLoading && !reminderError && reminders.length === 0 && (
          <div className="dashboard-card">
            <h3>No reminders found</h3>

            <p>
              Medication reminders will appear here after your medications are
              processed.
            </p>
          </div>
        )}

        {reminders.map((reminder, index) => (
          <div className="dashboard-card" key={reminder.id || index}>
            <h3>
              💊{" "}
              {reminder.medication_name ||
                reminder.medication?.name ||
                "Medication"}
            </h3>

            <p>
              <strong>Scheduled:</strong>{" "}
              {reminder.scheduled_time
                ? new Date(reminder.scheduled_time).toLocaleString()
                : "Not specified"}
            </p>

            <p>
              <strong>Status:</strong> {reminder.status || "pending"}
            </p>
          </div>
        ))}
      </div>
    );
  }

  // --------------------------------
  // PHARMACY PAGE
  // --------------------------------

  if (activeFeature === "pharmacy") {
    return (
      <div className="dashboard">
        <button onClick={goBack}>← Back</button>

        <h1>🏪 Pharmacy</h1>

        <div className="dashboard-card">
          <h3>Find Medicine</h3>

          <input
            type="text"
            value={medicineName}
            onChange={(e) => setMedicineName(e.target.value)}
            placeholder="Enter medicine name"
          />

          <button onClick={searchPharmacy} disabled={pharmacyLoading}>
            {pharmacyLoading ? "Searching..." : "Search"}
          </button>

          {pharmacyError && <p className="error">{pharmacyError}</p>}

          {pharmacyResults.map((pharmacy, index) => (
            <div className="dashboard-card" key={pharmacy.id || index}>
              <h3>{pharmacy.name || "Pharmacy"}</h3>

              <p>{pharmacy.address || "Address unavailable"}</p>

              {pharmacy.availability && (
                <p>Availability: {pharmacy.availability}</p>
              )}
            </div>
          ))}
        </div>
      </div>
    );
  }

  // --------------------------------
  // AI PAGE
  // --------------------------------

  if (activeFeature === "ai") {
    return (
      <div className="dashboard">
        <button onClick={goBack}>← Back</button>

        <h1>🤖 Medical AI Agent</h1>

        <div className="dashboard-card">
          <h3>Ask your medical AI</h3>

          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about your report..."
            rows={5}
          />

          <button onClick={askAI} disabled={aiLoading}>
            {aiLoading ? "Thinking..." : "Ask AI"}
          </button>

          {aiError && <p className="error">{aiError}</p>}

          {aiAnswer && (
            <div className="dashboard-card">
              <h3>AI Response</h3>

              <p>{aiAnswer}</p>
            </div>
          )}
        </div>
      </div>
    );
  }

  // --------------------------------
  // REPORTS PAGE
  // --------------------------------

  if (activeFeature === "reports") {
    return (
      <div className="dashboard">
        <button onClick={goBack}>← Back</button>

        <h1>📄 Medical Reports</h1>

        <div className="dashboard-card">
          <h3>Upload Medical Report</h3>

          <p>Upload your PDF medical report for extraction and analysis.</p>

          <input type="file" accept=".pdf,.txt" id="report-upload" />

          <button
            onClick={async () => {
              const input = document.getElementById("report-upload");

              if (!input || !input.files || input.files.length === 0) {
                alert("Please select a report first.");
                return;
              }

              const file = input.files[0];

              const formData = new FormData();

              formData.append("file", file);

              try {
                await API.post("/reports/upload", formData, {
                  headers: {
                    "Content-Type": "multipart/form-data",
                  },
                });

                alert("Report uploaded successfully!");
              } catch (err) {
                console.error("Upload error:", err);

                alert(err.response?.data?.detail || "Report upload failed.");
              }
            }}
          >
            Upload Report
          </button>
        </div>
      </div>
    );
  }

  // --------------------------------
  // MAIN DASHBOARD
  // --------------------------------

  return (
    <div className="dashboard">
      <h1>Medical AI Dashboard</h1>

      {error && <p className="error">{error}</p>}

      {user && (
        <div className="welcome-card">
          <h2>Welcome, {user.full_name}</h2>

          <p>{user.email}</p>
        </div>
      )}

      <div className="dashboard-grid">
        <div className="dashboard-card">
          <h3>📄 Medical Reports</h3>

          <p>Upload and analyze your medical reports.</p>

          <button onClick={() => openFeature("reports")}>Upload Report</button>
        </div>

        <div className="dashboard-card">
          <h3>💊 Medications</h3>

          <p>Manage your medications and prescriptions.</p>

          <button onClick={() => openFeature("medications")}>
            View Medicines
          </button>
        </div>

        <div className="dashboard-card">
          <h3>⏰ Reminders</h3>

          <p>Check your upcoming medication doses.</p>

          <button onClick={() => openFeature("reminders")}>
            View Reminders
          </button>
        </div>

        <div className="dashboard-card">
          <h3>🏪 Pharmacy</h3>

          <p>Find medicines available nearby.</p>

          <button onClick={() => openFeature("pharmacy")}>Find Medicine</button>
        </div>

        <div className="dashboard-card">
          <h3>🤖 AI Agent</h3>

          <p>Ask questions about your medical information.</p>

          <button onClick={() => openFeature("ai")}>Ask AI</button>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
