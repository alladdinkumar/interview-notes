(() => {
  const root = document.body.dataset.root || "";
  const KEY = "interview-notes.known";
  let known = {};
  try { known = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch { /* private mode */ }

  // Search over titles, keywords and questions.
  const box = document.getElementById("search"), list = document.getElementById("results"), index = window.NOTES_INDEX || [];
  function find(text) {
    const words = text.toLowerCase().split(/\s+/).filter(Boolean), hits = [];
    const all = (s) => words.every((w) => s.toLowerCase().includes(w));
    for (const n of index) {
      if (all(`${n.t} ${n.s}`)) hits.push([0, n.t, n.s, n.u]);
      else if (all(`${n.t} ${n.k}`)) hits.push([2, n.t, `${n.s}, keyword`, n.u]);
      n.q.forEach((q, i) => { if (all(q)) hits.push([1, q, `${n.s}: ${n.t}`, `${n.u}#q${i + 1}`]); });
    }
    return hits.sort((a, b) => a[0] - b[0]).slice(0, 30);
  }
  box.addEventListener("input", () => {
    list.replaceChildren();
    list.hidden = box.value.trim().length < 2;
    if (list.hidden) return;
    const hits = find(box.value);
    if (!hits.length) { const li = document.createElement("li"); li.className = "none"; li.textContent = "Nothing found. Try fewer words."; list.append(li); }
    for (const [, title, where, url] of hits) {
      const li = document.createElement("li"), a = document.createElement("a"), small = document.createElement("small");
      a.href = root + url; a.textContent = title.replace(/[`*]/g, ""); small.textContent = where; a.append(small); li.append(a); list.append(li);
    }
  });
  document.addEventListener("click", (e) => { if (!e.target.closest(".search")) list.hidden = true; });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") list.hidden = true; });

  // Answers: open all, open the one linked to, open all when printing.
  const answers = [...document.querySelectorAll("details.qa")], toggle = document.getElementById("toggle");
  if (toggle && answers.length) {
    toggle.hidden = false;
    toggle.addEventListener("click", () => {
      const open = toggle.textContent.startsWith("Show");
      answers.forEach((d) => { d.open = open; });
      toggle.textContent = open ? "Hide all answers" : "Show all answers";
    });
  }
  const openLinked = () => { const d = /^#q\d+$/.test(location.hash) && document.querySelector(location.hash); if (d) { d.open = true; d.scrollIntoView(); } };
  addEventListener("hashchange", openLinked); openLinked();
  addEventListener("beforeprint", () => answers.forEach((d) => { d.open = true; }));

  // How well each topic is known, kept in this browser.
  const article = document.querySelector("article[data-id]"), know = document.getElementById("know");
  if (article && know) {
    know.value = known[article.dataset.id] || "";
    know.addEventListener("change", () => {
      if (know.value) known[article.dataset.id] = know.value; else delete known[article.dataset.id];
      try { localStorage.setItem(KEY, JSON.stringify(known)); } catch { /* private mode */ }
    });
  }
  document.querySelectorAll(".topics li[data-id]").forEach((li) => { li.dataset.know = known[li.dataset.id] || ""; });
  document.querySelectorAll("small[data-section]").forEach((el) => {
    const ready = Object.entries(known).filter(([id, v]) => v === "3" && (id === el.dataset.section || id.startsWith(el.dataset.section + "/"))).length;
    if (ready) el.textContent = `${Math.min(ready, +el.dataset.total)} of ${el.dataset.total} interview ready`;
  });
  if (matchMedia("(max-width: 860px)").matches) document.querySelectorAll(".side details").forEach((d) => { d.open = false; });
})();
