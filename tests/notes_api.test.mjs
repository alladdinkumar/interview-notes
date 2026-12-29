// Runs the browser's note-saving code against a small stand-in for the GitHub API.
import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("../web/notes-api.js", import.meta.url), "utf8");

function setup(files = {}, { token = "t" } = {}) {
  const calls = [];
  const store = new Map(token ? [["interview-notes.token", token]] : []), session = new Map();
  const storage = (m) => ({ getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: (k) => m.delete(k) });
  const sha = (s) => "sha" + s.length + s.slice(-3);
  const reply = (status, body) => ({ ok: status < 400, status, headers: { get: () => null }, json: async () => body });
  const fetch = async (url, opt = {}) => {
    calls.push({ url, ...opt });
    const u = new URL(url);
    if (u.pathname.includes("/git/trees/")) return reply(200, { tree: Object.keys(files).map((path) => ({ path, type: "blob" })) });
    const path = decodeURIComponent(u.pathname.split("/contents/")[1]);
    if (opt.method === "PUT") {
      const body = JSON.parse(opt.body);
      if (!opt.headers.Authorization) return reply(401, {});
      if (files[path] !== undefined && body.sha !== sha(files[path])) return reply(409, {});
      files[path] = Buffer.from(body.content, "base64").toString("utf8");
      return reply(200, { content: { sha: sha(files[path]) } });
    }
    if (files[path] === undefined) return reply(404, {});
    return reply(200, { content: Buffer.from(files[path], "utf8").toString("base64"), sha: sha(files[path]) });
  };
  const ctx = { fetch, URL, TextEncoder, TextDecoder, btoa, atob, Uint8Array, encodeURIComponent, console,
    localStorage: storage(store), sessionStorage: storage(session) };
  ctx.window = ctx;
  vm.runInNewContext(source, ctx);
  return { api: ctx.createNotesApi({ owner: "o", repo: "r", branch: "main" }), files, calls, store, session };
}

test("creates a new folder and note, keeping non-English text", async () => {
  const { api, files } = setup();
  await api.save("C++-Coding/new topic/my note.md", "नोट — done", null);
  assert.equal(files["C++-Coding/new topic/my note.md"], "नोट — done");
});

test("folder names with + are encoded in the address", async () => {
  const { api, calls } = setup();
  await api.save("C++-Coding/x.md", "a", null);
  assert.match(calls.at(-1).url, /C%2B%2B-Coding\/x\.md/);
});

test("reads a note and saves an edit over it", async () => {
  const { api, files } = setup({ "OS/a.md": "one" });
  const note = await api.load("OS/a.md");
  assert.equal(note.text, "one");
  await api.save("OS/a.md", "two", note.sha);
  assert.equal(files["OS/a.md"], "two");
});

test("refuses to overwrite when the note changed on another device", async () => {
  const { api, files } = setup({ "OS/a.md": "one" });
  const note = await api.load("OS/a.md");
  files["OS/a.md"] = "changed elsewhere";
  await assert.rejects(api.save("OS/a.md", "mine", note.sha), /changed on another device/i);
  assert.equal(files["OS/a.md"], "changed elsewhere");
});

test("refuses to create over a note that already exists", async () => {
  const { api, files } = setup({ "OS/a.md": "one" });
  await assert.rejects(api.save("OS/a.md", "mine", null), /already/i);
  assert.equal(files["OS/a.md"], "one");
});

test("says what to do when there is no token", async () => {
  const { api } = setup({}, { token: "" });
  await assert.rejects(api.save("OS/a.md", "x", null), /Set up this device/);
});

test("a missing note loads as nothing", async () => {
  const { api } = setup();
  assert.equal(await api.load("OS/none.md"), null);
});

test("lists folders from GitHub, without private or tool folders", async () => {
  const { api } = setup({ "OS/01-a/notes.md": "", "OS/01-a/notes.pdf": "", "tools/build.py": "", "_techniques/x.md": "", ".github/a.yml": "", "README.md": "" });
  const tree = await api.tree();
  assert.deepEqual([...tree.folders], ["OS", "OS/01-a"]);
  assert.deepEqual([...tree.notes], ["OS/01-a/notes.md"]);
});

test("turns what was typed into a safe path", () => {
  const { api } = setup();
  assert.equal(api.path(" /Networking//11-new/ ", "my note"), "Networking/11-new/my note.md");
  assert.equal(api.path("OS", "a.md"), "OS/a.md");
  assert.equal(api.path("OS", "TCP/IP: why?"), "OS/TCP-IP- why-.md");
  for (const bad of ["", "../x", "tools", ".github/workflows", "_techniques", "a/../../b", "Data", "site/x"]) assert.throws(() => api.path(bad, "n"), undefined, bad);
  assert.throws(() => api.path("OS", "  "));
});

test("only opens and saves notes, whatever the link says", async () => {
  const { api, calls } = setup({ ".github/workflows/pages.yml": "x", "tools/build.py": "x" });
  for (const bad of [".github/workflows/pages.yml", ".github/x.md", "../other/contents/a.md", "OS/../tools/x.md", "tools/x.md", "OS/a.py", "README.md", "OS//a.md", "_data/x.md"]) {
    await assert.rejects(api.load(bad), /not a note/, bad);
    await assert.rejects(api.save(bad, "x", "sha"), /not a note/, bad);
  }
  assert.equal(calls.length, 0);
});

test("a token can be kept for this tab only", () => {
  const { api, store, session } = setup({}, { token: "" });
  api.setToken(" abc ", false);
  assert.ok(api.hasToken());
  assert.equal(store.size, 0);
  assert.equal(session.get("interview-notes.token"), "abc");
  api.setToken("def", true);
  assert.equal(session.size, 0);
  api.forgetToken();
  assert.equal(api.hasToken(), false);
});
