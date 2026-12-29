// Reads and writes notes in the GitHub repository. The token stays in this browser.
(() => {
  const KEY = "interview-notes.token";
  const RESERVED = new Set(["data", "docs", "tools", "tests", "web", "site", "build", "node_modules"]);

  const encode = (text) => {
    const bytes = new TextEncoder().encode(text);
    let bin = "";
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(bin);
  };
  const decode = (b64) => new TextDecoder().decode(Uint8Array.from(atob(String(b64).replace(/\s/g, "")), (c) => c.charCodeAt(0)));

  window.createNotesApi = ({ owner, repo, branch }) => {
    const base = `https://api.github.com/repos/${owner}/${repo}`;
    const token = () => { try { return sessionStorage.getItem(KEY) || localStorage.getItem(KEY) || ""; } catch { return ""; } };
    const headers = () => Object.assign({ Accept: "application/vnd.github+json" }, token() ? { Authorization: `Bearer ${token()}` } : {});
    // Only notes: never a workflow, a setting, or a path that climbs out of the notes folders.
    function url(path) {
      const parts = String(path).split("/");
      if (parts.length < 2 || !/\.md$/i.test(path) || parts.some((p) => !p.trim() || /^[._]/.test(p) || p.includes("\\")) || RESERVED.has(parts[0].toLowerCase())) throw new Error("That is not a note.");
      return `${base}/contents/${parts.map(encodeURIComponent).join("/")}`;
    }

    async function call(address, options = {}) {
      try {
        return await fetch(address, { cache: "no-store", ...options, headers: headers() });
      } catch {
        throw new Error("Could not reach GitHub. Check the connection and try again. Your text is still here.");
      }
    }

    return {
      hasToken: () => Boolean(token()),
      setToken(value, remember) { this.forgetToken(); (remember ? localStorage : sessionStorage).setItem(KEY, value.trim()); },
      forgetToken() { localStorage.removeItem(KEY); sessionStorage.removeItem(KEY); },

      path(folder, name) {
        const clean = (part) => part.trim().replace(/[\\:*?"<>|\x00-\x1f]/g, "-");
        const parts = folder.split("/").map(clean).filter(Boolean);
        if (!parts.length) throw new Error("Type or pick a folder.");
        if (parts.some((p) => /^[._]/.test(p)) || RESERVED.has(parts[0].toLowerCase())) throw new Error(`"${folder.trim()}" is used by the site itself. Pick another folder name.`);
        const file = clean(name.replace(/\//g, "-")).replace(/\.md$/i, "").replace(/^[._]+/, "");
        if (!file) throw new Error("Give the note a name.");
        return [...parts, `${file}.md`].join("/");
      },

      async tree() {
        const r = await call(`${base}/git/trees/${branch}?recursive=1`);
        if (!r.ok) throw new Error("Could not list the folders from GitHub.");
        const paths = (await r.json()).tree.filter((x) => x.type === "blob").map((x) => x.path)
          .filter((p) => p.includes("/") && !/^[._]/.test(p) && !RESERVED.has(p.split("/")[0].toLowerCase()));
        const folders = new Set();
        for (const p of paths) {
          const parts = p.split("/").slice(0, -1);
          parts.forEach((_, i) => folders.add(parts.slice(0, i + 1).join("/")));
        }
        return { folders: [...folders].sort(), notes: paths.filter((p) => p.endsWith(".md")).sort() };
      },

      async load(path) {
        const r = await call(`${url(path)}?ref=${branch}`);
        if (r.status === 404) return null;
        if (!r.ok) throw new Error(`GitHub did not return the note (code ${r.status}).`);
        const data = await r.json();
        return { text: decode(data.content), sha: data.sha };
      },

      async save(path, text, sha) {
        if (!token()) throw new Error('No token on this device. Open "Set up this device" below, or use GitHub\'s editor.');
        if (!sha && await this.load(path)) throw new Error("A note with this name is already there. Open it from the list to edit it, or pick another name.");
        const body = { message: `${sha ? "Edit" : "Add"} ${path}`, content: encode(text), branch };
        if (sha) body.sha = sha;
        const r = await call(url(path), { method: "PUT", body: JSON.stringify(body) });
        if (r.status === 409 || r.status === 422) throw new Error("This note changed on another device since you opened it. Copy your text, open the note again, then add it.");
        if (r.status === 401) throw new Error("GitHub did not accept the token. It may have expired. Set up this device again.");
        if (r.status === 403 || r.status === 404) throw new Error("The token cannot write to this repository. It needs Contents: Read and write.");
        if (!r.ok) throw new Error(`GitHub could not save the note (code ${r.status}). Your text is still here.`);
        return (await r.json()).content.sha;
      },
    };
  };
})();
