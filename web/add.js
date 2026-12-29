(() => {
  const $ = (id) => document.getElementById(id), repo = window.NOTES_REPO, api = window.createNotesApi(repo), DRAFT = "interview-notes.draft";
  const say = (text, bad) => { $("status").textContent = text; $("status").className = bad ? "bad" : ""; };
  let tree = { folders: [], notes: [] }, opened = null, dirty = false;
  $("repo-name").textContent = repo.repo;
  $("setup").open = !api.hasToken();

  const github = () => {
    const at = opened ? `edit/${repo.branch}/${opened.path.split("/").map(encodeURIComponent).join("/")}` : `new/${repo.branch}?filename=${encodeURIComponent(`${$("folder").value.trim() || "My-Notes"}/${$("name").value.trim() || "note"}.md`)}`;
    $("on-github").href = `https://github.com/${repo.owner}/${repo.repo}/${at}`;
  };
  const showExisting = () => {
    const folder = $("folder").value.trim().replace(/\/+$/, ""), here = tree.notes.filter((p) => p.split("/").slice(0, -1).join("/") === folder), el = $("existing");
    el.replaceChildren();
    el.hidden = !here.length;
    if (here.length) {
      const p = document.createElement("p"); p.className = "hint"; p.textContent = "Already in this folder. Tap one to edit it:"; el.append(p);
      for (const path of here) { const b = document.createElement("button"); b.type = "button"; b.className = "quiet"; b.textContent = path.split("/").pop(); b.addEventListener("click", () => open(path)); el.append(b); }
    }
  };
  async function open(path) {
    if (dirty && $("text").value.trim() && path !== opened?.path) { say("Save or clear the text you are writing before opening another note.", true); return; }
    say("Opening the note.");
    try {
      const note = await api.load(path);
      if (!note) { say("That note is not on GitHub.", true); return; }
      opened = { path, sha: note.sha }; dirty = false;
      $("folder").value = path.split("/").slice(0, -1).join("/"); $("name").value = path.split("/").pop().replace(/\.md$/, ""); $("text").value = note.text;
      say(`Editing ${path}`); github(); showExisting();
    } catch (e) { say(e.message, true); }
  }
  $("note-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    let path;
    try { path = api.path($("folder").value, $("name").value); } catch (err) { say(err.message, true); return; }
    if (!$("text").value.trim()) { say("The note is empty.", true); return; }
    $("save").disabled = true; say("Saving.");
    try {
      const sha = await api.save(path, $("text").value, opened?.path === path ? opened.sha : null);
      opened = { path, sha }; dirty = false;
      try { localStorage.removeItem(DRAFT); } catch { /* private mode */ }
      if (!tree.notes.includes(path)) { tree.notes.push(path); const f = path.split("/").slice(0, -1).join("/"); if (!tree.folders.includes(f)) tree.folders.push(f); options(); }
      say(`Saved ${path}. Its page and PDF will be ready in a few minutes.`); showExisting(); github();
    } catch (err) { say(err.message, true); }
    $("save").disabled = false;
  });

  // A small preview that only ever builds text nodes, so nothing in a note can run.
  function inline(el, text) {
    for (const part of text.split(/(`[^`]+`|\*\*[^*]+\*\*)/)) {
      if (/^`.+`$/.test(part)) { const c = document.createElement("code"); c.textContent = part.slice(1, -1); el.append(c); }
      else if (/^\*\*.+\*\*$/.test(part)) { const b = document.createElement("b"); b.textContent = part.slice(2, -2); el.append(b); }
      else el.append(part);
    }
  }
  $("preview-button").addEventListener("click", () => {
    const out = $("preview"); out.replaceChildren(); out.hidden = false;
    let list = null, pre = null;
    for (const line of $("text").value.split("\n")) {
      if (/^\s*```/.test(line)) { if (pre) pre = null; else { pre = document.createElement("pre"); out.append(pre); } list = null; continue; }
      if (pre) { pre.append(line + "\n"); continue; }
      const h = line.match(/^(#{1,4})\s+(.*)/), b = line.match(/^\s*(?:[-*]|\d+\.)\s+(.*)/);
      if (b) { if (!list) { list = document.createElement("ul"); out.append(list); } const li = document.createElement("li"); inline(li, b[1]); list.append(li); continue; }
      list = null;
      if (!line.trim()) continue;
      const el = document.createElement(h ? `h${Math.max(2, h[1].length)}` : "p"); inline(el, h ? h[2] : line); out.append(el);
    }
  });
  $("save-token").addEventListener("click", () => { if (!$("token").value.trim()) { say("Paste the token first.", true); return; } api.setToken($("token").value, $("remember").checked); $("token").value = ""; $("setup").open = false; say("This device can now save notes."); });
  $("forget-token").addEventListener("click", () => { api.forgetToken(); say("Token removed from this device."); });

  const options = () => $("folders").replaceChildren(...tree.folders.map((f) => { const o = document.createElement("option"); o.value = f; return o; }));
  $("folder").addEventListener("input", () => { showExisting(); github(); });
  $("name").addEventListener("input", github);
  $("text").addEventListener("input", () => { dirty = true; try { localStorage.setItem(DRAFT, JSON.stringify({ f: $("folder").value, n: $("name").value, t: $("text").value })); } catch { /* private mode */ } });
  addEventListener("beforeunload", (e) => { if (dirty) e.preventDefault(); });

  const ask = new URLSearchParams(location.search);
  if (ask.get("folder")) $("folder").value = ask.get("folder");
  if (ask.get("edit")) open(ask.get("edit"));
  else { try { const d = JSON.parse(localStorage.getItem(DRAFT) || "null"); if (d && d.t) { $("folder").value = d.f; $("name").value = d.n; $("text").value = d.t; dirty = true; say("Brought back the note you had not saved."); } } catch { /* private mode */ } }
  github();
  api.tree().then((t) => { tree = t; options(); showExisting(); }).catch((e) => say(e.message, true));
})();
