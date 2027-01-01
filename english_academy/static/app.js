const state = {
  user: null,
  bootstrap: null,
  lesson: null,
  renderedLessonId: null,
  currentSkill: "reading",
  authMode: "login",
  placementQuestions: null,
  reviewItems: [],
  recognition: null,
  lessonStartedAt: Date.now()
};

const levels = ["A1", "A2", "B1", "B2", "C1"];
const skills = ["reading", "writing", "speaking"];
const skillLabels = { reading: "Reading", writing: "Writing", speaking: "Speaking" };
const byId = (id) => document.getElementById(id);

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "\"": "&quot;",
    "'": "&#039;"
  })[character]);
}

async function api(path, options = {}) {
  const config = { credentials: "same-origin", ...options };
  if (config.body && typeof config.body !== "string") {
    config.headers = { "Content-Type": "application/json", ...(config.headers || {}) };
    config.body = JSON.stringify(config.body);
  }
  const response = await fetch(path, config);
  let data = {};
  try {
    data = await response.json();
  } catch (error) {
    data = {};
  }
  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("/api/auth/")) {
      showAuth();
    }
    throw new Error(data.error || `Erreur ${response.status}`);
  }
  return data;
}

function notify(message) {
  const toast = byId("toast");
  toast.textContent = message;
  toast.classList.remove("hidden");
  window.clearTimeout(notify.timeout);
  notify.timeout = window.setTimeout(() => toast.classList.add("hidden"), 3500);
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("ea-theme", theme);
}

function showAuth() {
  state.user = null;
  state.bootstrap = null;
  state.lesson = null;
  byId("app-view").classList.add("hidden");
  byId("auth-view").classList.remove("hidden");
}

async function refreshBootstrap(resetLesson = false) {
  const data = await api("/api/bootstrap");
  state.bootstrap = data;
  if (resetLesson || !state.lesson) {
    state.lesson = data.current_lesson;
    state.renderedLessonId = null;
  }
  byId("nav-level").textContent = data.profile.general_level;
  return data;
}

async function enterApp(user) {
  state.user = user;
  await refreshBootstrap(true);
  byId("auth-view").classList.add("hidden");
  byId("app-view").classList.remove("hidden");
  const settings = state.bootstrap.settings;
  setTheme(settings.theme);
  byId("settings-theme").value = settings.theme;
  byId("settings-goal").value = settings.daily_goal;
  await showView("dashboard");
}

function questionMarkup(question, prefix, answer = "") {
  const meta = question.level ? `<span class="level-pill">${escapeHtml(question.skill || "")} · ${escapeHtml(question.level)}</span>` : "";
  const audio = question.audio ? `<button class="secondary" type="button" data-speak-text="${escapeHtml(question.audio)}">Écouter</button>` : "";
  const prompt = `<p>${escapeHtml(question.prompt)}</p>${audio}${meta}`;
  if (question.options) {
    const options = question.options.map((option) => `<label><input type="radio" name="${prefix}-${escapeHtml(question.id)}" value="${escapeHtml(option)}" ${answer === option ? "checked" : ""}> ${escapeHtml(option)}</label>`).join("");
    return `<div class="question" data-question-id="${escapeHtml(question.id)}">${prompt}<div>${options}</div></div>`;
  }
  return `<div class="question" data-question-id="${escapeHtml(question.id)}">${prompt}<textarea data-question-id="${escapeHtml(question.id)}" data-text="true" rows="4" placeholder="Ta réponse en anglais...">${escapeHtml(answer)}</textarea></div>`;
}

function getAnswers(containerId, prefix) {
  const answers = {};
  document.querySelectorAll(`#${containerId} .question`).forEach((question) => {
    const id = question.dataset.questionId;
    const textarea = question.querySelector("textarea[data-question-id]");
    if (textarea) {
      answers[id] = textarea.value;
      return;
    }
    const checked = document.querySelector(`input[name="${prefix}-${id}"]:checked`);
    answers[id] = checked ? checked.value : "";
  });
  return answers;
}

function correctionMarkup(result) {
  const feedback = (result.feedback || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const corrected = result.corrected_text ? `<p class="eyebrow">Version corrigée</p><p class="corrected-text">${escapeHtml(result.corrected_text)}</p>` : "";
  const provider = result.provider === "mistral" ? "Correction IA Mistral" : "Correction locale disponible";
  return `<strong>Score : ${Math.round((result.score || 0) * 100)} %</strong><ul>${feedback}</ul>${corrected}<small class="muted">${provider}</small>`;
}

function skillBars(profile) {
  return skills.map((skill) => {
    const level = profile[`${skill}_level`];
    const progress = ((levels.indexOf(level) + 1) / levels.length) * 100;
    return `<div class="skill-row"><div class="skill-label"><span>${skillLabels[skill]}</span><span>${level}</span></div><div class="progress-track"><div class="progress-fill" style="width:${progress}%"></div></div></div>`;
  }).join("");
}

function renderDashboard() {
  if (!state.bootstrap) return;
  const { profile, stats, current_lesson: lesson } = state.bootstrap;
  byId("stat-general").textContent = profile.general_level;
  byId("stat-general-detail").textContent = `Reading ${profile.reading_level} · Writing ${profile.writing_level} · Speaking ${profile.speaking_level}`;
  byId("stat-lessons").textContent = stats.lessons_completed;
  byId("stat-words").textContent = stats.words_learned;
  byId("stat-rate").textContent = `${stats.success_rate} %`;
  byId("stat-time").textContent = `${Math.round(stats.learning_seconds / 60)} min d'apprentissage`;
  byId("skill-bars").innerHTML = skillBars(profile);
  byId("due-reviews").textContent = stats.due_reviews;
  byId("next-lesson-title").textContent = lesson.title;
  byId("next-lesson-info").textContent = `${lesson.level} · ${lesson.theme}. Une même leçon relie la lecture, l'écriture et l'oral.`;
}

function activateSkill(skill) {
  state.currentSkill = skill;
  document.querySelectorAll(".lesson-tabs button").forEach((button) => button.classList.toggle("active", button.dataset.skill === skill));
  ["reading", "writing", "speaking"].forEach((name) => byId(`${name}-panel`).classList.toggle("hidden", name !== skill));
}

function renderLesson() {
  const lesson = state.lesson;
  if (!lesson) return;
  const isNewLesson = state.renderedLessonId !== lesson.id;
  if (isNewLesson) {
    state.renderedLessonId = lesson.id;
    state.lessonStartedAt = Date.now();
    byId("writing-text").value = "";
    byId("speaking-transcript").value = "";
    byId("writing-result").classList.add("hidden");
    byId("reading-result").classList.add("hidden");
    byId("speaking-result").classList.add("hidden");
    byId("coach-messages").innerHTML = '<p class="muted">Le coach joue un interlocuteur anglophone et adapte ses questions.</p>';
  }
  byId("lesson-theme").textContent = lesson.theme;
  byId("lesson-title").textContent = lesson.title;
  byId("lesson-level").textContent = lesson.level;
  byId("reading-text").textContent = lesson.reading.text;
  byId("reading-vocab").innerHTML = lesson.reading.vocabulary.map((item) => `<span class="vocab-chip" title="${escapeHtml(item.translation)}">${escapeHtml(item.term)} · ${escapeHtml(item.translation)}</span>`).join("");
  if (isNewLesson || !byId("reading-questions").children.length) {
    byId("reading-questions").innerHTML = lesson.reading.questions.map((question) => questionMarkup(question, "reading")).join("");
  }
  byId("writing-prompt").textContent = lesson.writing.prompt;
  byId("speaking-prompt").textContent = lesson.speaking.prompt;
  activateSkill(state.currentSkill);
}

async function showView(view) {
  if (!state.bootstrap && view !== "dashboard") return;
  document.querySelectorAll(".view").forEach((section) => section.classList.add("hidden"));
  let target = `view-${view}`;
  const titles = {
    dashboard: "Bonjour !",
    placement: "Test de positionnement",
    reading: "Reading",
    writing: "Writing",
    speaking: "Speaking",
    reviews: "Révisions",
    progress: "Progression",
    vocabulary: "Vocabulaire",
    settings: "Paramètres"
  };
  byId("page-title").textContent = titles[view] || "English Academy";
  if (["reading", "writing", "speaking"].includes(view)) {
    target = "view-lesson";
    state.currentSkill = view;
    if (!state.lesson) state.lesson = state.bootstrap.current_lesson;
    renderLesson();
  }
  byId(target).classList.remove("hidden");
  document.querySelectorAll("#main-nav button").forEach((button) => button.classList.toggle("active", button.dataset.view === view));
  if (view === "dashboard") renderDashboard();
  if (view === "placement") await renderPlacement();
  if (view === "reviews") await loadReviews();
  if (view === "progress") await loadProgress();
  if (view === "vocabulary") await loadVocabulary();
  if (view === "settings") renderSettings();
}

async function renderPlacement() {
  if (!state.placementQuestions) {
    const data = await api("/api/placement/questions");
    state.placementQuestions = data.questions;
  }
  byId("placement-questions").innerHTML = state.placementQuestions.map((question) => questionMarkup(question, "placement")).join("");
  byId("placement-result").classList.add("hidden");
}

function renderPlacementResult(result) {
  const levelsMarkup = skills.map((skill) => `<article class="card stat-card"><span>${skillLabels[skill]}</span><strong>${result.levels[skill]}</strong><small>Niveau attribué d'après tes réponses</small></article>`).join("");
  byId("placement-result").innerHTML = `<h3>Ton niveau initial : ${result.general_level}</h3><div class="stats-grid">${levelsMarkup}</div><p class="muted">Le parcours continuera à s'ajuster avec tes productions réelles.</p><button class="primary" type="button" data-view="dashboard">Voir mon tableau de bord</button>`;
  byId("placement-result").classList.remove("hidden");
}

function renderReadingResult(result) {
  const details = result.details.map((item) => `<li>${item.correct ? "✓" : "✗"} Réponse attendue : ${escapeHtml(item.expected)}</li>`).join("");
  byId("reading-result").innerHTML = `<strong>Score de lecture : ${Math.round(result.score * 100)} %</strong><p>${escapeHtml(result.feedback[0])}</p><ul>${details}</ul><button class="secondary" type="button" data-skill="writing">Continuer vers Writing</button>`;
  byId("reading-result").classList.remove("hidden");
}

async function submitReading(event) {
  event.preventDefault();
  const answers = getAnswers("reading-questions", "reading");
  try {
    const data = await api(`/api/lessons/${state.lesson.id}/reading`, { method: "POST", body: { answers, duration_seconds: Math.round((Date.now() - state.lessonStartedAt) / 1000) } });
    renderReadingResult(data.result);
    await refreshBootstrap();
    notify("Lecture enregistrée. Le vocabulaire a été ajouté à tes révisions.");
  } catch (error) {
    notify(error.message);
  }
}

async function submitWriting() {
  const text = byId("writing-text").value.trim();
  if (!text) return notify("Écris d'abord une production en anglais.");
  try {
    const data = await api(`/api/lessons/${state.lesson.id}/writing`, { method: "POST", body: { text, duration_seconds: Math.round((Date.now() - state.lessonStartedAt) / 1000) } });
    byId("writing-result").innerHTML = correctionMarkup(data.result);
    byId("writing-result").classList.remove("hidden");
    await refreshBootstrap();
    notify("Ton texte et sa correction sont sauvegardés.");
  } catch (error) {
    notify(error.message);
  }
}

function appendCoach(message, user = false) {
  const element = document.createElement("div");
  element.className = `coach-message${user ? " user" : ""}`;
  element.textContent = message;
  byId("coach-messages").appendChild(element);
  element.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function submitCoach(event) {
  event.preventDefault();
  const input = byId("coach-input");
  const message = input.value.trim();
  if (!message) return;
  appendCoach(message, true);
  input.value = "";
  try {
    const data = await api("/api/coach", { method: "POST", body: { message, lesson_id: state.lesson.id } });
    appendCoach(data.reply);
  } catch (error) {
    appendCoach(error.message);
  }
}

function setupSpeechRecognition() {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    byId("speech-status").textContent = "La reconnaissance vocale n'est pas disponible ; saisis la transcription.";
    byId("speak-record").disabled = true;
    return null;
  }
  const recognition = new Recognition();
  recognition.lang = "en-GB";
  recognition.interimResults = true;
  recognition.continuous = false;
  recognition.onresult = (event) => {
    const transcript = Array.from(event.results).map((result) => result[0].transcript).join(" ");
    byId("speaking-transcript").value = transcript;
  };
  recognition.onerror = (event) => {
    byId("speech-status").textContent = `Reconnaissance vocale : ${event.error}. Tu peux saisir la transcription.`;
  };
  recognition.onend = () => {
    byId("speak-record").disabled = false;
    byId("speak-stop").disabled = true;
    byId("speech-status").textContent = "Enregistrement terminé. Vérifie la transcription.";
  };
  return recognition;
}

async function submitSpeaking() {
  const transcript = byId("speaking-transcript").value.trim();
  if (!transcript) return notify("Parle ou saisis une transcription avant l'analyse.");
  try {
    const data = await api(`/api/lessons/${state.lesson.id}/speaking`, { method: "POST", body: { transcript, duration_seconds: Math.round((Date.now() - state.lessonStartedAt) / 1000) } });
    byId("speaking-result").innerHTML = correctionMarkup(data.result);
    byId("speaking-result").classList.remove("hidden");
    await refreshBootstrap();
    notify("Ton expression orale est sauvegardée.");
  } catch (error) {
    notify(error.message);
  }
}

async function nextLesson() {
  const lessons = state.bootstrap.lessons;
  const index = lessons.findIndex((lesson) => lesson.id === state.lesson.id);
  if (index < 0 || index >= lessons.length - 1) return notify("Tu as atteint la dernière leçon du parcours.");
  try {
    const data = await api(`/api/lessons/${lessons[index + 1].id}`);
    state.lesson = data.lesson;
    state.renderedLessonId = null;
    state.currentSkill = "reading";
    renderLesson();
    notify(`Leçon ouverte : ${data.lesson.title}`);
  } catch (error) {
    notify(error.message);
  }
}

async function loadReviews() {
  const data = await api("/api/reviews");
  state.reviewItems = data.items;
  renderReview();
}

function renderReview() {
  const item = state.reviewItems[0];
  byId("reviews-count").textContent = state.reviewItems.length;
  byId("reviews-empty").classList.toggle("hidden", Boolean(item));
  byId("review-card").classList.toggle("hidden", !item);
  if (!item) return;
  byId("review-type").textContent = item.item_type === "word" ? "Flashcard de vocabulaire" : item.item_type === "grammar" ? "Révision de grammaire" : "Révision de phrase";
  byId("review-prompt").textContent = item.prompt;
  byId("review-answer").textContent = item.answer || "Réutilise cette structure dans une phrase personnelle.";
  byId("review-answer").classList.add("hidden");
}

async function answerReview(correct) {
  const item = state.reviewItems[0];
  if (!item) return;
  try {
    await api(`/api/reviews/${item.id}`, { method: "POST", body: { correct } });
    state.reviewItems.shift();
    renderReview();
    await refreshBootstrap();
    notify(correct ? "Révision validée, prochaine échéance programmée." : "Cette notion reviendra plus tôt.");
  } catch (error) {
    notify(error.message);
  }
}

async function loadProgress() {
  const data = await api("/api/progress");
  const stats = data.stats;
  byId("progress-stats").innerHTML = `
    <article class="card stat-card"><span>Niveau général</span><strong>${data.profile.general_level}</strong><small>Progression CECRL</small></article>
    <article class="card stat-card"><span>Leçons</span><strong>${stats.lessons_completed}</strong><small>terminées</small></article>
    <article class="card stat-card"><span>Réussite</span><strong>${stats.success_rate} %</strong><small>moyenne des exercices</small></article>
    <article class="card stat-card"><span>Temps</span><strong>${Math.round(stats.learning_seconds / 60)}</strong><small>minutes</small></article>`;
  byId("progress-strengths").innerHTML = data.strengths.map((item) => `<p>${escapeHtml(item)}</p>`).join("");
  byId("progress-weaknesses").innerHTML = data.weaknesses.map((item) => `<p>${escapeHtml(item)}</p>`).join("");
  drawChart(data.history);
  byId("history-list").textContent = data.history.length ? `Dernières séances : ${data.history.slice(-5).map((entry) => entry.date).join(", ")}` : "Tes graphiques apparaîtront après tes premiers exercices.";
}

function drawChart(history) {
  const svg = byId("progress-chart");
  if (!history.length) {
    svg.innerHTML = '<text x="300" y="110" text-anchor="middle" fill="var(--muted)">Pas encore de données</text>';
    return;
  }
  const colors = { reading: "#5b5bd6", writing: "#0e9384", speaking: "#dd2b88" };
  const x = (index) => history.length === 1 ? 300 : 40 + index * (520 / (history.length - 1));
  const y = (value) => 180 - value * 140;
  let content = '<line x1="40" y1="40" x2="560" y2="40" stroke="var(--border)"/><line x1="40" y1="110" x2="560" y2="110" stroke="var(--border)"/><line x1="40" y1="180" x2="560" y2="180" stroke="var(--border)"/>';
  skills.forEach((skill) => {
    const points = history.map((entry, index) => entry[skill] === null ? null : `${x(index)},${y(entry[skill])}`).filter(Boolean).join(" ");
    if (points) content += `<polyline points="${points}" fill="none" stroke="${colors[skill]}" stroke-width="3"/>`;
    history.forEach((entry, index) => {
      if (entry[skill] !== null) content += `<circle cx="${x(index)}" cy="${y(entry[skill])}" r="4" fill="${colors[skill]}"/>`;
    });
  });
  svg.innerHTML = content;
}

async function loadVocabulary() {
  const data = await api("/api/vocabulary");
  byId("vocabulary-count").textContent = data.items.length;
  byId("vocabulary-list").innerHTML = data.items.length ? data.items.map((item) => `<article class="card vocabulary-item"><span class="level-pill">${escapeHtml(item.level)}</span><strong>${escapeHtml(item.term)}</strong><p>${escapeHtml(item.translation)}</p><small class="muted">${item.correct_count}/${item.review_count} révisions réussies · ${escapeHtml(item.status)}</small></article>`).join("") : '<div class="card empty-state">Ton vocabulaire se remplira après tes premières lectures.</div>';
}

function renderSettings() {
  if (!state.bootstrap) return;
  byId("settings-theme").value = state.bootstrap.settings.theme;
  byId("settings-goal").value = state.bootstrap.settings.daily_goal;
}

async function saveSettings(event) {
  event.preventDefault();
  try {
    const data = await api("/api/settings", { method: "PUT", body: { theme: byId("settings-theme").value, daily_goal: Number(byId("settings-goal").value) } });
    state.bootstrap.settings = data.settings;
    setTheme(data.settings.theme);
    notify("Paramètres enregistrés.");
  } catch (error) {
    notify(error.message);
  }
}

async function logout() {
  try {
    await api("/api/auth/logout", { method: "POST" });
  } catch (error) {
    notify(error.message);
  }
  showAuth();
}

byId("login-tab").addEventListener("click", () => {
  state.authMode = "login";
  byId("login-tab").classList.add("active");
  byId("register-tab").classList.remove("active");
  byId("auth-submit").textContent = "Se connecter";
  byId("auth-password").autocomplete = "current-password";
});

byId("register-tab").addEventListener("click", () => {
  state.authMode = "register";
  byId("register-tab").classList.add("active");
  byId("login-tab").classList.remove("active");
  byId("auth-submit").textContent = "Créer mon compte";
  byId("auth-password").autocomplete = "new-password";
});

byId("auth-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  byId("auth-error").classList.add("hidden");
  try {
    const data = await api(`/api/auth/${state.authMode === "login" ? "login" : "register"}`, {
      method: "POST",
      body: { email: byId("auth-email").value, password: byId("auth-password").value }
    });
    await enterApp(data.user);
    if (state.authMode === "register") await showView("placement");
  } catch (error) {
    byId("auth-error").textContent = error.message;
    byId("auth-error").classList.remove("hidden");
  }
});

document.addEventListener("click", (event) => {
  const viewButton = event.target.closest("[data-view]");
  if (viewButton) showView(viewButton.dataset.view).catch((error) => notify(error.message));
  const skillButton = event.target.closest("[data-skill]");
  if (skillButton) activateSkill(skillButton.dataset.skill);
  const speechButton = event.target.closest("[data-speak-text]");
  if (speechButton && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(speechButton.dataset.speakText);
    utterance.lang = "en-GB";
    window.speechSynthesis.speak(utterance);
  }
});

byId("reading-form").addEventListener("submit", submitReading);
byId("writing-submit").addEventListener("click", submitWriting);
byId("speaking-submit").addEventListener("click", submitSpeaking);
byId("coach-form").addEventListener("submit", submitCoach);
byId("placement-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const answers = getAnswers("placement-questions", "placement");
    const data = await api("/api/placement", { method: "POST", body: { answers } });
    renderPlacementResult(data.result);
    await refreshBootstrap(true);
    notify("Ton niveau initial est enregistré.");
  } catch (error) {
    notify(error.message);
  }
});
byId("start-lesson").addEventListener("click", () => showView("reading"));
byId("dashboard-placement").addEventListener("click", () => showView("placement"));
byId("next-lesson").addEventListener("click", nextLesson);
byId("show-answer").addEventListener("click", () => byId("review-answer").classList.toggle("hidden"));
byId("review-correct").addEventListener("click", () => answerReview(true));
byId("review-incorrect").addEventListener("click", () => answerReview(false));
byId("settings-form").addEventListener("submit", saveSettings);
byId("logout-button").addEventListener("click", logout);
byId("settings-logout").addEventListener("click", logout);
byId("theme-toggle").addEventListener("click", async () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  setTheme(theme);
  if (state.user && state.bootstrap) {
    try {
      const data = await api("/api/settings", { method: "PUT", body: { theme, daily_goal: state.bootstrap.settings.daily_goal } });
      state.bootstrap.settings = data.settings;
    } catch (error) {
      notify(error.message);
    }
  }
});
byId("speak-record").addEventListener("click", () => {
  if (!state.recognition) state.recognition = setupSpeechRecognition();
  if (!state.recognition) return;
  try {
    state.recognition.start();
    byId("speak-record").disabled = true;
    byId("speak-stop").disabled = false;
    byId("speech-status").textContent = "Je t'écoute en anglais...";
  } catch (error) {
    notify("La reconnaissance vocale est déjà en cours ou indisponible.");
  }
});
byId("speak-stop").addEventListener("click", () => {
  if (state.recognition) state.recognition.stop();
});

setTheme(localStorage.getItem("ea-theme") || "light");
api("/api/me").then((data) => enterApp(data.user)).catch(() => showAuth());
