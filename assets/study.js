(() => {
  "use strict";

  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => Array.from(document.querySelectorAll(selector));
  const root = document.body.dataset.root;
  const page = document.body.dataset.page;
  const dataElement = $("#page-data");
  const data = dataElement ? JSON.parse(dataElement.textContent) : {};
  const escape = (value) => String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);

  function restoreLegacyLink() {
    if (page !== "home") return false;
    const fragment = location.hash.slice(1);
    const domainQuiz = /^(c[12]d[1-5])-quiz$/.exec(fragment);
    const target = domainQuiz ? domainQuiz[1] : fragment;
    if (!target || target === "home") return false;
    const link = $$("#nav a[data-route]").find((item) => item.dataset.route === target);
    if (!link) return false;
    location.replace(link.href + (domainQuiz ? "#quiz" : ""));
    return true;
  }

  if (restoreLegacyLink()) return;
  window.addEventListener("hashchange", restoreLegacyLink);

  const menu = $("#menu");
  const sidebar = $("#side");
  const scrim = $("#nav-scrim");
  const main = $("#main");
  const wide = window.matchMedia("(min-width: 1000px)");
  let desktopOpen = true;
  let drawerOpen = false;
  try {
    desktopOpen = localStorage.getItem("aplus-contents") !== "closed";
  } catch {}

  function updateContents() {
    const open = wide.matches ? desktopOpen : drawerOpen;
    document.body.classList.toggle("contents-closed", !open);
    document.body.classList.toggle("contents-drawer-open", !wide.matches && open);
    sidebar.hidden = !open;
    menu.setAttribute("aria-expanded", String(open));
    $("#menu-label").textContent = open ? "Hide contents" : "Show contents";
    scrim.hidden = wide.matches || !open;
    main.inert = !wide.matches && open;
  }

  function closeDrawer() {
    drawerOpen = false;
    updateContents();
    menu.focus();
  }

  menu.addEventListener("click", () => {
    if (wide.matches) {
      desktopOpen = !desktopOpen;
      try {
        localStorage.setItem("aplus-contents", desktopOpen ? "open" : "closed");
      } catch {}
      updateContents();
      return;
    }
    if (drawerOpen) {
      closeDrawer();
      return;
    }
    drawerOpen = true;
    updateContents();
    sidebar.tabIndex = -1;
    sidebar.focus({ preventScroll: true });
  });

  scrim.addEventListener("click", closeDrawer);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && drawerOpen) closeDrawer();
  });
  wide.addEventListener("change", () => {
    const focusWasInSidebar = sidebar.contains(document.activeElement);
    drawerOpen = false;
    updateContents();
    if (focusWasInSidebar && sidebar.hidden) menu.focus();
  });
  updateContents();

  const learnedKey = "aplus-learned";
  let learned = new Set();
  const check = $("[data-learn]");

  function paintProgress() {
    for (const domain of $$("#nav [data-domain]")) {
      const links = Array.from(domain.querySelectorAll("[data-objective]"));
      let completed = 0;
      for (const link of links) {
        const done = learned.has(link.dataset.objective);
        link.classList.toggle("ok", done);
        if (done) completed += 1;
      }
      domain.querySelector("[data-progress]").textContent = `${completed}/${links.length}`;
      const segment = document.querySelector(`[data-segment="${domain.dataset.domain}"]`);
      if (segment) {
        const percent = `${Math.round(100 * completed / links.length)}%`;
        segment.style.setProperty("--p", percent);
        segment.querySelector(".fill").style.height = percent;
        segment.querySelector("small").textContent = `${completed}/${links.length} learned`;
      }
    }
    for (const link of $$("[data-lesson-link]")) {
      link.classList.toggle("lesson-learned", learned.has(link.dataset.lessonLink));
    }
    if (check) {
      check.checked = learned.has(check.dataset.learn);
      check.parentElement.classList.toggle("is", check.checked);
    }
  }

  function restoreProgress() {
    try {
      const saved = JSON.parse(localStorage.getItem(learnedKey) || "[]");
      learned = new Set(Array.isArray(saved) ? saved : []);
    } catch {}
    paintProgress();
  }

  if (check) {
    check.addEventListener("change", () => {
      if (check.checked) learned.add(check.dataset.learn);
      else learned.delete(check.dataset.learn);
      try {
        localStorage.setItem(learnedKey, JSON.stringify([...learned]));
      } catch {}
      paintProgress();
    });
  }
  window.addEventListener("pageshow", restoreProgress);
  window.addEventListener("storage", (event) => {
    if (event.key === learnedKey || event.key === null) restoreProgress();
  });
  restoreProgress();

  function shuffled(items) {
    const result = [...items];
    for (let index = result.length - 1; index > 0; index -= 1) {
      const swap = Math.floor(Math.random() * (index + 1));
      [result[index], result[swap]] = [result[swap], result[index]];
    }
    return result;
  }

  function renderQuiz(box, score, questions) {
    let answered = 0;
    let correct = 0;
    const paintScore = () => {
      score.textContent = `${correct} of ${answered} correct · ${questions.length} total`;
    };
    box.innerHTML = questions.map((question, index) => {
      const options = shuffled(question.o.map((_, option) => option)).map((option) =>
        `<button type="button" class="opt" data-choice="${option}">${escape(question.o[option])}</button>`
      ).join("");
      return `<div class="q"><p class="qt"><i>${index + 1}.</i>${escape(question.q)}</p><div class="opts">${options}</div><p class="ex" tabindex="-1" hidden></p></div>`;
    }).join("");

    box.querySelectorAll(".q").forEach((item, index) => {
      const question = questions[index];
      const buttons = item.querySelectorAll(".opt");
      const feedback = item.querySelector(".ex");
      for (const button of buttons) {
        button.addEventListener("click", (event) => {
          answered += 1;
          const wasCorrect = Number(button.dataset.choice) === question.a;
          if (wasCorrect) correct += 1;
          else button.classList.add("wrong");

          for (const option of buttons) {
            option.disabled = true;
            if (Number(option.dataset.choice) === question.a) option.classList.add("right");
          }
          const answer = wasCorrect ? "Correct." : `The correct answer is ${question.o[question.a]}.`;
          feedback.innerHTML = `<strong>${escape(answer)}</strong> ${escape(question.e)}`;
          feedback.hidden = false;
          paintScore();
          if (event.detail === 0) feedback.focus({ preventScroll: true });
        });
      }
    });
    paintScore();
  }

  if (data.questions) {
    const box = $("#quiz .qs");
    const score = $("#quiz .score");
    const reset = $("[data-reset-quiz]");
    renderQuiz(box, score, data.questions);
    reset.addEventListener("click", () => {
      renderQuiz(box, score, data.questions);
      box.querySelector(".opt")?.focus();
    });
  }

  if (data.exam) {
    const buttons = $$("[data-set]");
    const box = $("#examq .qs");
    const score = $("#examq .score");
    const title = $("#examq .practice-title");
    const chooseSet = (core) => {
      const pool = core ? data.exam[core] : Object.values(data.exam).flat();
      title.textContent = core ? `Core ${core} set` : "Mixed set";
      for (const button of buttons) button.setAttribute("aria-pressed", String(Number(button.dataset.set) === core));
      renderQuiz(box, score, shuffled(pool).slice(0, core ? 30 : 40));
    };
    for (const button of buttons) button.addEventListener("click", () => chooseSet(Number(button.dataset.set)));
    chooseSet(1);
  }

  if (data.ports) {
    const ports = data.ports;
    const box = $("#pq .qs");
    const score = $("#pq .score");
    $("#ptable tbody").innerHTML = ports.map(([number, name, protocol, use]) =>
      `<tr><td>${escape(number)}</td><td>${escape(name)}</td><td>${escape(protocol)}</td><td>${escape(use)}</td></tr>`
    ).join("");

    const practicePorts = () => {
      const questions = shuffled(ports).slice(0, 15).map(([number, name, protocol, use], index) => {
        const distractors = shuffled(ports.filter((row) => row[1] !== name)).slice(0, 3);
        if (index % 2) {
          return { q: `Which protocol uses port ${number}?`,
            o: [name, ...distractors.map((row) => row[1])], a: 0,
            e: `Port ${number} is used by ${name}. ${use}` };
        }
        return { q: `Which port does ${name} use by default?`,
          o: [String(number), ...distractors.map((row) => String(row[0]))], a: 0,
          e: `${name} uses ${number} (${protocol}). ${use}` };
      });
      renderQuiz(box, score, questions);
    };
    $("#pnew").addEventListener("click", practicePorts);
    practicePorts();
  }

  if (data.acronyms) {
    const table = $("#atable tbody");
    const filter = $("#acrf");
    const show = () => {
      const query = filter.value.trim().toLowerCase();
      table.innerHTML = data.acronyms.filter((row) =>
        row.some((part) => part.toLowerCase().includes(query))
      ).map(([short, full]) => `<tr><td><b>${escape(short)}</b></td><td>${escape(full)}</td></tr>`).join("");
    };
    filter.addEventListener("input", show);
    show();
  }

  const search = $("#q");
  const results = $("#results");
  let indexPromise;

  function loadSearchIndex() {
    if (!indexPromise) {
      indexPromise = new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = `${root}assets/search-index.js`;
        script.onload = () => resolve(window.studySearchIndex);
        script.onerror = reject;
        document.head.append(script);
      });
    }
    return indexPromise;
  }

  search.addEventListener("input", async () => {
    const query = search.value.trim().toLowerCase();
    if (query.length < 2) {
      results.replaceChildren();
      return;
    }
    try {
      const index = await loadSearchIndex();
      if (search.value.trim().toLowerCase() !== query) return;
      const hits = index.map((lesson) => {
        const text = lesson.text.toLowerCase();
        const first = text.indexOf(query);
        const mentions = text.split(query).length - 1;
        const rank = mentions + (lesson.title.toLowerCase().includes(query) ? 50 : 0);
        return { lesson, first, rank };
      }).filter(({ rank }) => rank).sort((a, b) => b.rank - a.rank).slice(0, 20);
      results.innerHTML = hits.map(({ lesson, first }) => {
        const start = Math.max(0, first - 38);
        const end = first + query.length;
        const excerpt = first < 0 ? "" : `<small>${start ? "…" : ""}${escape(lesson.text.slice(start, first))}<mark>${escape(lesson.text.slice(first, end))}</mark>${escape(lesson.text.slice(end, end + 56))}…</small>`;
        return `<li><a href="${root}learn/${lesson.id}.html"><b>${escape(lesson.title)}</b><small>${escape(lesson.domain)}</small>${excerpt}</a></li>`;
      }).join("") || '<li class="note">No matching lessons.</li>';
    } catch {
      indexPromise = undefined;
      if (search.value.trim().toLowerCase() === query) {
        results.innerHTML = '<li class="note">Search is unavailable.</li>';
      }
    }
  });
})();
