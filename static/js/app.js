const form = document.querySelector("#match-form");
const fileInput = document.querySelector("#resume");
const dropZone = document.querySelector("#drop-zone");
const fileStatus = document.querySelector("#file-status");
const jobInput = document.querySelector("#job-description");
const jobCount = document.querySelector("#job-count");
const maxPdfBytes = 5 * 1024 * 1024;

function showFile(file, error = "") {
  if (!error && file) {
    if (!file.name.toLowerCase().endsWith(".pdf")) error = "Choose a PDF file.";
    else if (file.size === 0) error = "The selected file is empty.";
    else if (file.size > maxPdfBytes) error = "Choose a PDF of 5 MiB or less.";
  }

  fileStatus.classList.toggle("error", Boolean(error));
  if (error) {
    fileInput.value = "";
    fileStatus.textContent = error;
  } else if (file) {
    const size = file.size < 1024 * 1024
      ? `${Math.max(1, Math.ceil(file.size / 1024))} KiB`
      : `${(file.size / (1024 * 1024)).toFixed(2)} MiB`;
    fileStatus.textContent = `${file.name} selected (${size}).`;
  } else {
    fileStatus.textContent = "No file selected.";
  }
}

fileInput.addEventListener("change", () => showFile(fileInput.files[0]));

dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropZone.classList.add("dragging");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("dragging");
  if (fileInput.disabled) return;
  const files = event.dataTransfer.files;
  if (files.length !== 1) {
    showFile(null, "Drop one PDF at a time.");
    return;
  }
  fileInput.files = files;
  showFile(fileInput.files[0]);
});

jobInput.addEventListener("input", () => {
  jobCount.textContent = `${jobInput.value.length.toLocaleString("en-US")} / 10,000`;
});


const analyzeButton = document.querySelector("#analyze-button");
const buttonLabel = document.querySelector("#button-label");
const spinner = analyzeButton.querySelector(".spinner");
const analysisStatus = document.querySelector("#analysis-status");

function setStatus(message, isError = false) {
  clearDashboard();
  analysisStatus.classList.toggle("error", isError);
  analysisStatus.textContent = message;
}

function setBusy(busy) {
  analyzeButton.disabled = busy;
  fileInput.disabled = busy;
  jobInput.disabled = busy;
  spinner.hidden = !busy;
  buttonLabel.textContent = busy ? "Analyzing..." : "Analyze resume";
  form.setAttribute("aria-busy", String(busy));
}

// Clear the previous result when the user changes either input.
fileInput.addEventListener("change", () => setStatus(""));
jobInput.addEventListener("input", () => setStatus(""));
dropZone.addEventListener("drop", () => {
  if (!fileInput.disabled) setStatus("");
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (analyzeButton.disabled) return;

  const file = fileInput.files[0];
  const job = jobInput.value.trim();

  if (!file) {
    setStatus("Choose a PDF resume before analyzing.", true);
    fileInput.focus();
    return;
  }
  if (job.length < 50 || job.length > 10000) {
    setStatus("Enter a job description between 50 and 10,000 characters.", true);
    jobInput.focus();
    return;
  }

  const data = new FormData();
  data.append("resume", file);
  data.append("job_description", job);

  setStatus("Analyzing your resume...");
  setBusy(true);

  try {
    const response = await fetch("/api/analyze", { method: "POST", body: data });
    const result = await response.json().catch(() => null);

    if (!response.ok) {
      setStatus(result?.message || "Analysis failed. Please try again.", true);
      return;
    }
    if (!result || !["full", "lightweight"].includes(result.mode)) {
      setStatus("The server returned an unexpected response. Please try again.", true);
      return;
    }

    if (result.score === null) {
      setStatus(`Score unavailable (${result.mode} mode).`);
      renderDashboard(result);
    } else if (Number.isFinite(result.score)) {
      setStatus(`Analysis complete (${result.mode} mode).`);
      renderDashboard(result);
    } else {
      setStatus("The server returned an unreadable score. Please try again.", true);
    }
  } catch {
    setStatus("Could not reach the server. Check that it is running and try again.", true);
  } finally {
    setBusy(false);
  }
});
