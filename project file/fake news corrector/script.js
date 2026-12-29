const newsText = document.getElementById("newsText");
const characterCount = document.getElementById("characterCount");
const analyseButton = document.getElementById("analyseButton");
const buttonText = document.getElementById("buttonText");
const clearButton = document.getElementById("clearButton");
const sampleButton = document.getElementById("sampleButton");
const clearHistoryButton = document.getElementById("clearHistoryButton");
const errorMessage = document.getElementById("errorMessage");
const emptyResult = document.getElementById("emptyResult");
const resultContent = document.getElementById("resultContent");
const predictionLabel = document.getElementById("predictionLabel");
const statusDot = document.getElementById("statusDot");
const confidenceValue = document.getElementById("confidenceValue");
const progressFill = document.getElementById("progressFill");
const explanationText = document.getElementById("explanationText");
const termList = document.getElementById("termList");
const historyList = document.getElementById("historyList");
const newsGrid = document.getElementById("newsGrid");
const moduleBadge = document.getElementById("moduleBadge");
const temperature = document.getElementById("temperature");
const temperatureValue = document.getElementById("temperatureValue");
const maxTokens = document.getElementById("maxTokens");
const tokenValue = document.getElementById("tokenValue");

const sampleText =
    "SHOCKING BREAKING NEWS!!! Scientists have exposed a secret miracle cure that doctors do not want you to know. Share this unbelievable discovery before it goes viral!";

function updateCharacterCount() {
    characterCount.textContent = `${newsText.value.length.toLocaleString()} / 10,000 characters`;
}

updateCharacterCount();
newsText.addEventListener("input", () => {
    updateCharacterCount();
    errorMessage.textContent = "";
});

temperature.addEventListener("input", () => {
    temperatureValue.textContent = (temperature.value / 100).toFixed(2);
});

maxTokens.addEventListener("input", () => {
    tokenValue.textContent = maxTokens.value;
});

clearButton.addEventListener("click", () => {
    newsText.value = "";
    updateCharacterCount();
    errorMessage.textContent = "";
    emptyResult.hidden = false;
    resultContent.hidden = true;
});

sampleButton.addEventListener("click", () => {
    newsText.value = sampleText;
    updateCharacterCount();
    newsText.focus();
});

analyseButton.addEventListener("click", analyseNews);
newsText.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") analyseNews();
});

async function analyseNews() {
    const text = newsText.value.trim();
    if (!text) {
        errorMessage.textContent = "Please enter a headline or news article.";
        newsText.focus();
        return;
    }

    analyseButton.disabled = true;
    buttonText.textContent = "Analyzing...";
    errorMessage.textContent = "";

    try {
        const response = await fetch("/api/analyse", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Unable to analyse the news.");

        displayResult(data);
        await loadHistory();
    } catch (error) {
        errorMessage.textContent = error.message;
    } finally {
        analyseButton.disabled = false;
        buttonText.textContent = "⌕ Analyze Content";
    }
}

function displayResult(data) {
    const isReal = data.label === "Likely Real";
    emptyResult.hidden = true;
    resultContent.hidden = false;
    predictionLabel.textContent = data.label;
    confidenceValue.textContent = `${data.confidence.toFixed(1)}%`;
    explanationText.textContent = data.explanation;
    statusDot.style.background = isReal ? "#43d5a1" : "#ff6978";
    progressFill.style.width = `${data.confidence}%`;
    progressFill.style.background = isReal ? "#43d5a1" : "#ff6978";

    termList.replaceChildren();
    if (data.suspicious_terms && data.suspicious_terms.length) {
        data.suspicious_terms.forEach((term) => {
            const chip = document.createElement("span");
            chip.className = "term-chip";
            chip.textContent = term;
            termList.appendChild(chip);
        });
    }
}

async function loadHistory() {
    try {
        const response = await fetch("/api/history");
        const data = await response.json();
        if (!response.ok) throw new Error("Unable to load history.");
        renderHistory(data.history);
    } catch (error) {
        historyList.innerHTML = `<p class="empty-log">${escapeHtml(error.message)}</p>`;
    }
}

function renderHistory(history) {
    historyList.replaceChildren();
    if (!history.length) {
        historyList.innerHTML = '<p class="empty-log">Waiting for analysis...</p>';
        return;
    }

    history.forEach((item) => {
        const row = document.createElement("article");
        row.className = "log-item";
        const isReal = item.label === "Likely Real";
        row.innerHTML = `
            <span class="log-status ${isReal ? "real" : "fake"}"></span>
            <div>
                <p>${escapeHtml(item.text.slice(0, 145))}${item.text.length > 145 ? "..." : ""}</p>
                <small>${item.confidence.toFixed(1)}% confidence · ${escapeHtml(item.created_at)}</small>
            </div>
            <strong class="${isReal ? "real-text" : "fake-text"}">${escapeHtml(item.label)}</strong>
        `;
        historyList.appendChild(row);
    });
}

clearHistoryButton.addEventListener("click", async () => {
    await fetch("/api/history", { method: "DELETE" });
    await loadHistory();
});

let activeCategory = "Viral";

document.querySelectorAll(".module-button").forEach((button) => {
    button.addEventListener("click", () => {
        document.querySelectorAll(".module-button").forEach((item) => item.classList.remove("active"));
        button.classList.add("active");
        activeCategory = button.dataset.category;
        moduleBadge.textContent = `Module: ${activeCategory}`;
        if (["News", "Climate", "Viral", "Mental Health"].includes(activeCategory)) {
            loadNews(activeCategory);
        }
    });
});

async function loadNews(category = activeCategory) {
    newsGrid.innerHTML = '<p class="empty-log">Loading live articles...</p>';
    try {
        const response = await fetch(`/api/news?category=${encodeURIComponent(category)}`);
        const data = await response.json();
        renderNews(data.articles);
    } catch (error) {
        newsGrid.innerHTML = '<p class="empty-log">Live news is temporarily unavailable.</p>';
    }
}

function renderNews(articles) {
    newsGrid.replaceChildren();
    articles.forEach((article) => {
        const card = document.createElement("article");
        card.className = "news-card";

        const source = document.createElement("span");
        source.className = "news-source";
        source.textContent = article.source;

        const title = document.createElement("h3");
        title.textContent = article.title;

        const description = document.createElement("p");
        description.textContent = article.description;

        const footer = document.createElement("div");
        footer.className = "news-card-footer";

        const analyze = document.createElement("button");
        analyze.type = "button";
        analyze.textContent = "Analyze article";
        analyze.addEventListener("click", () => {
            newsText.value = `${article.title}. ${article.description}`;
            updateCharacterCount();
            document.querySelector(".dashboard").scrollIntoView({ behavior: "smooth" });
            newsText.focus();
        });

        if (article.link) {
            const link = document.createElement("a");
            link.href = article.link;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "Open source";
            footer.append(analyze, link);
        } else {
            footer.append(analyze);
        }

        card.append(source, title, description, footer);
        newsGrid.appendChild(card);
    });
}

document.getElementById("refreshNews").addEventListener("click", () => loadNews(activeCategory));

function escapeHtml(value) {
    const div = document.createElement("div");
    div.textContent = value;
    return div.innerHTML;
}

loadHistory();
loadNews();

let installPrompt = null;
const installButton = document.createElement("button");
installButton.type = "button";
installButton.className = "refresh-button";
installButton.textContent = "Install App";
installButton.hidden = true;
document.querySelector(".topbar").appendChild(installButton);

window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    installPrompt = event;
    installButton.hidden = false;
});

installButton.addEventListener("click", async () => {
    if (!installPrompt) return;
    installPrompt.prompt();
    await installPrompt.userChoice;
    installPrompt = null;
    installButton.hidden = true;
});

window.addEventListener("appinstalled", () => {
    installButton.hidden = true;
});

if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
        navigator.serviceWorker.register("/sw.js").catch(() => {});
    });
}
