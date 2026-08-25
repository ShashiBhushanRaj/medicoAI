import { useState } from "react";
import API from "../services/api";

function ReportUpload() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    setMessage("");
    setError("");

    if (!selectedFile) {
      setFile(null);
      return;
    }

    // Allow PDF and common image formats
    const allowedTypes = [
      "application/pdf",
      "image/jpeg",
      "image/png",
      "image/jpg",
    ];

    if (!allowedTypes.includes(selectedFile.type)) {
      setError("Please select a PDF, JPG, or PNG file.");
      setFile(null);
      return;
    }

    setFile(selectedFile);
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a medical report first.");
      return;
    }

    setUploading(true);
    setMessage("");
    setError("");

    try {
      const formData = new FormData();

      formData.append("file", file);

      const response = await API.post("/reports/upload", formData);

      console.log("Upload response:", response.data);

      setMessage("Report uploaded successfully!");
      setFile(null);
    } catch (error) {
      console.error("Upload error:", error);

      if (error.response) {
        setError(error.response.data?.detail || "Report upload failed.");
      } else {
        setError("Unable to connect to the server.");
      }
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="section-card">
      <h2>📄 Upload Medical Report</h2>

      <p>Upload your medical report for analysis.</p>

      <div className="upload-box">
        <input
          type="file"
          accept=".pdf,.jpg,.jpeg,.png"
          onChange={handleFileChange}
        />

        {file && (
          <div className="selected-file">
            <p>
              <strong>Selected file:</strong>
            </p>

            <p>{file.name}</p>

            <p>Size: {(file.size / 1024 / 1024).toFixed(2)} MB</p>
          </div>
        )}

        {error && <p className="error">{error}</p>}

        {message && <p className="success">{message}</p>}

        <button onClick={handleUpload} disabled={!file || uploading}>
          {uploading ? "Uploading..." : "Upload Report"}
        </button>
      </div>
    </div>
  );
}

export default ReportUpload;
