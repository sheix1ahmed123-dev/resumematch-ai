const themeButton = document.querySelector("#theme-toggle");
const printButton = document.querySelector("#print-report");
const themeKey = "resumematch-theme";

function setTheme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  themeButton.setAttribute("aria-pressed", String(dark));
  window.dispatchEvent(new Event("resumematch-theme-change"));
}

let savedTheme = null;
try {
  savedTheme = localStorage.getItem(themeKey);
} catch {
  // The control still works for this page when browser storage is unavailable.
}

const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
setTheme(savedTheme === "dark" || (savedTheme !== "light" && systemDark));

themeButton.addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme !== "dark";
  setTheme(dark);
  try {
    localStorage.setItem(themeKey, dark ? "dark" : "light");
  } catch {
    // Keep the selected theme for this page.
  }
});

printButton.addEventListener("click", () => window.print());
