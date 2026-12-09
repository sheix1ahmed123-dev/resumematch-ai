const dashboard = document.querySelector("#results");
const numberLabel = new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 });
const sectionLabels = {
  skills: "Skills",
  experience_keywords: "Experience keywords",
  education: "Education",
  overall_text_similarity: "Overall text similarity",
};
const componentLabels = {
  tfidf: "TF-IDF text similarity",
  semantic: "Semantic similarity",
  skills: "Skill overlap",
};
let sectionChart = null;

function clearDashboard() {
  if (sectionChart) {
    sectionChart.destroy();
    sectionChart = null;
  }
  dashboard.hidden = true;
  document.querySelector("#score-ring").style.setProperty("--fill", "0deg");
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function renderChips(id, skills, kind) {
  const container = document.querySelector(id);
  container.replaceChildren();
  if (!skills.length) {
    container.append(element("span", "None detected."));
    return;
  }
  for (const skill of skills) {
    container.append(element("span", skill, `skill-chip ${kind}`));
  }
}

function renderComponents(components) {
  const body = document.querySelector("#component-rows");
  body.replaceChildren();

  for (const [key, label] of Object.entries(componentLabels)) {
    const item = components[key];
    const row = document.createElement("tr");
    const heading = element("th", label);
    heading.scope = "row";
    row.append(heading);

    if (item.status === "used") {
      row.append(
        element("td", `${numberLabel.format(item.value * 100)}%`),
        element("td", `${numberLabel.format(item.weight * 100)}%`),
        element("td", item.points.toFixed(2))
      );
    } else {
      const detail = element("td", item.status === "disabled"
        ? "Disabled in this mode" : "Unavailable");
      detail.colSpan = 2;
      row.append(detail, element("td", "0.00"));
    }
    body.append(row);
  }
}

function chartThemeColors() {
  const palette = getComputedStyle(document.documentElement);
  return {
    text: palette.getPropertyValue("--muted").trim(),
    grid: palette.getPropertyValue("--border").trim(),
    bar: palette.getPropertyValue("--accent").trim(),
  };
}

window.addEventListener("resumematch-theme-change", () => {
  if (!sectionChart) return;
  const colors = chartThemeColors();
  sectionChart.data.datasets[0].backgroundColor = colors.bar;
  sectionChart.options.scales.x.ticks.color = colors.text;
  sectionChart.options.scales.y.ticks.color = colors.text;
  sectionChart.options.scales.x.grid.color = colors.grid;
  sectionChart.update("none");
});

function renderSections(scores) {
  const values = document.querySelector("#section-values");
  const canvas = document.querySelector("#section-chart");
  values.replaceChildren();
  const labels = [];
  const data = [];

  for (const [key, label] of Object.entries(sectionLabels)) {
    const value = scores[key];
    const available = Number.isFinite(value);
    values.append(element("dt", label), element("dd",
      available ? `${numberLabel.format(value)} / 100` : "Unavailable"));
    if (available) {
      labels.push(label);
      data.push(value);
    }
  }

  canvas.parentElement.hidden = !window.Chart || !data.length;
  if (canvas.parentElement.hidden) return;

  const colors = chartThemeColors();
  sectionChart = new window.Chart(canvas, {
    type: "bar",
    data: {
      labels,
      datasets: [{ data, backgroundColor: colors.bar, borderRadius: 5 }],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      animation: !window.matchMedia("(prefers-reduced-motion: reduce)").matches,
      plugins: { legend: { display: false } },
      scales: {
        x: { min: 0, max: 100, ticks: { color: colors.text }, grid: { color: colors.grid } },
        y: { ticks: { color: colors.text }, grid: { display: false } },
      },
    },
  });
}

function renderDashboard(result) {
  clearDashboard();
  dashboard.hidden = false;

  const score = result.score;
  const hasScore = Number.isFinite(score);
  document.querySelector("#score-value").textContent = hasScore ? score.toFixed(2) : "N/A";
  document.querySelector("#result-mode").textContent =
    result.mode === "full" ? "Full mode" : "Lightweight mode";

  const ring = document.querySelector("#score-ring");
  ring.getBoundingClientRect();
  ring.style.setProperty("--fill", `${hasScore ? score * 3.6 : 0}deg`);

  renderComponents(result.components);
  renderChips("#matched-skills", result.matched_skills, "matched");
  renderChips("#missing-skills", result.missing_skills, "missing");

  const list = document.querySelector("#suggestions");
  list.replaceChildren();
  for (const suggestion of result.suggestions) {
    const li = document.createElement("li");
    li.append(
      element("span", suggestion.priority, `priority ${suggestion.priority.toLowerCase()}`),
      element("strong", suggestion.action),
      element("p", suggestion.reason)
    );
    list.append(li);
  }
  if (!result.suggestions.length) {
    list.append(element("li", "No suggestions from the current rules."));
  }

  renderSections(result.section_scores);
}
