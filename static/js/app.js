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

form.addEventListener("submit", (event) => event.preventDefault());
