const reportSection = document.querySelector("#results");
const analyzeView = document.querySelector("#analyze-view");
const themeControl = document.querySelector("#theme-toggle");

function updateThemeLabel() {
  const dark = document.documentElement.dataset.theme === "dark";
  themeControl.textContent = dark ? "Light mode" : "Dark mode";
  themeControl.setAttribute("aria-label", "Dark mode");
}

updateThemeLabel();
window.addEventListener("resumematch-theme-change", updateThemeLabel);

function updateReportView() {
  const visible = !reportSection.hidden;
  analyzeView.hidden = visible;
  document.body.classList.toggle("show-report", visible);
  if (!visible) return;

  document.querySelector("#report-file").textContent =
    document.querySelector("#resume").files[0]?.name || "";
  document.querySelector("#score-total").textContent =
    document.querySelector("#score-value").textContent;
  document.querySelector("#results-title").focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

new MutationObserver(updateReportView).observe(reportSection, {
  attributes: true,
  attributeFilter: ["hidden"],
});

document.querySelector("#another-resume").addEventListener("click", () => {
  const formElement = document.querySelector("#match-form");
  formElement.reset();
  const resumeField = document.querySelector("#resume");
  const jobField = document.querySelector("#job-description");
  resumeField.dispatchEvent(new Event("change"));
  jobField.dispatchEvent(new Event("input"));
  updateReportView();
  resumeField.focus();
});