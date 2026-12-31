
import { useRef, useState } from "react";
import { FileText, Upload, X } from "lucide-react";

function FileUpload({ onUpload, uploading }) {
  const inputRef = useRef(null);
  const [selectedFiles, setSelectedFiles] = useState([]);

  function handleFiles(event) {
    const files = Array.from(event.target.files || []);

    const pdfFiles = files.filter(
      (file) => file.type === "application/pdf" ||
        file.name.toLowerCase().endsWith(".pdf")
    );

    setSelectedFiles((previous) => [...previous, ...pdfFiles]);

    event.target.value = "";
  }

  function removeFile(index) {
    setSelectedFiles((previous) =>
      previous.filter((_, currentIndex) => currentIndex !== index)
    );
  }

  async function handleUpload() {
    if (selectedFiles.length === 0) return;

    await onUpload(selectedFiles);
    setSelectedFiles([]);
  }

  return (
    <section className="upload-panel">
      <div className="section-heading">
        <Upload size={19} />
        <h2>Upload documents</h2>
      </div>

      <div
        className="drop-area"
        onClick={() => inputRef.current?.click()}
      >
        <FileText size={35} />

        <p>Choose PDF documents</p>
        <span>Click to browse your files</span>

        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          multiple
          hidden
          onChange={handleFiles}
        />
      </div>

      {selectedFiles.length > 0 && (
        <div className="selected-files">
          {selectedFiles.map((file, index) => (
            <div className="file-item" key={`${file.name}-${index}`}>
              <FileText size={17} />

              <span>{file.name}</span>

              <button
                type="button"
                onClick={() => removeFile(index)}
                aria-label={`Remove ${file.name}`}
              >
                <X size={16} />
              </button>
            </div>
          ))}
        </div>
      )}

      <button
        className="primary-button upload-button"
        disabled={uploading || selectedFiles.length === 0}
        onClick={handleUpload}
      >
        {uploading ? "Processing PDFs..." : "Upload and process"}
      </button>
    </section>
  );
}

export default FileUpload;
