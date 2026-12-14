const apiOrigin = document.querySelector('meta[name="venturemind-api-origin"]').content;
const byId = (id) => document.getElementById(id);
const form = byId("brief");
const generate = byId("generate");
const report = byId("report");
const download = byId("download");

function showFeedback(message, error = false) {
    const feedback = byId("feedback");
    feedback.textContent = message;
    feedback.hidden = !message;
    feedback.classList.toggle("error", error);
}

async function request(path, options) {
    const response = await fetch(apiOrigin + path, options);
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "The request could not be completed.");
    return payload;
}

function showExperiment(experiment) {
    if (!experiment) return;
    byId("experiment-title").textContent = experiment.version + " training experiment";
    byId("experiment-id").textContent = experiment.id;
    byId("experiment-status").textContent = experiment.status === "succeeded" ? "Completed" : experiment.status;
    byId("experiment-model").textContent = experiment.base_model;
    byId("experiment-win-rate").textContent = new Intl.NumberFormat("en-IN", {
        style: "percent",
        minimumFractionDigits: 2,
    }).format(experiment.best_win_rate);
    byId("experiment-iterations").textContent = experiment.iterations_completed + " / " + experiment.max_iterations;
    byId("experiment").hidden = false;
}

async function loadDashboard() {
    try {
        const { configured, model, sources, experiment, question_limit, evidence_limit } = await request("/api/dashboard");
        byId("connection").textContent = configured ? "Model configured · " + model : "Model setup required";
        showExperiment(experiment);
        if (question_limit) byId("question").maxLength = question_limit;
        if (evidence_limit) byId("evidence").maxLength = evidence_limit;
        byId("sources").closest("details").hidden = sources.length === 0;
        for (const source of sources) {
            const row = document.createElement("div");
            row.className = "source";
            const label = document.createElement("label");
            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.name = "source";
            checkbox.value = source.id;
            label.append(checkbox, " " + source.title + " · " + source.publisher);
            const limitation = document.createElement("small");
            limitation.textContent = source.limitation;
            row.append(label, limitation);
            byId("sources").append(row);
        }
        generate.disabled = !configured;
        if (!configured) showFeedback("Set MODEL_ENDPOINT on the server to generate reports.");
    } catch {
        byId("connection").textContent = "Dashboard unavailable";
        showFeedback("Could not load the dashboard. Refresh to try again.", true);
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const language = byId("language").value;
    const question = byId("question").value.trim();
    if (!question) {
        showFeedback("Enter a business question.", true);
        byId("question").focus();
        return;
    }
    generate.disabled = true;
    report.hidden = true;
    download.hidden = true;
    byId("empty").hidden = false;
    byId("empty").textContent = "Preparing your strategy report. The free inference queue may take a minute…";
    showFeedback("Generating report…");
    try {
        const payload = await request("/api/report", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                question,
                language,
                evidence: byId("evidence").value,
                sources: new FormData(form).getAll("source"),
            }),
        });
        report.lang = language;
        report.textContent = payload.report;
        report.hidden = false;
        download.hidden = false;
        byId("empty").hidden = true;
        showFeedback("Report ready.");
    } catch (error) {
        byId("empty").textContent = "Submit your brief again to generate a report.";
        showFeedback(error.message, true);
    } finally {
        generate.disabled = false;
    }
});

download.addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([report.textContent], { type: "text/markdown;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "venturemind-report.md";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
});

loadDashboard();
