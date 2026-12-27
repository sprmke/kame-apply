#!/usr/bin/env node
import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import fs from "node:fs";
import net from "node:net";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { stripVTControlCharacters } from "node:util";

const SELF = fileURLToPath(import.meta.url);
const ROOT = fs.realpathSync(path.resolve(path.dirname(SELF), "../../.."));
const DIR = path.join(ROOT, ".local/verify");
const STATE_FILE = path.join(DIR, "state.json");
const PROFILE = path.join(DIR, "chrome-profile");
const RUN_DIR = path.join(DIR, "run");
const API_DIR = path.join(ROOT, "apps/api");
const WEB_DIR = path.join(ROOT, "apps/web");
const COMPOSE = ["compose", "-f", path.join(ROOT, "infra/docker-compose.dev.yml")];
const EVIDENCE_ROOT = path.join(
  os.homedir(),
  "Projects/personal-projects/kame-ops/state/evidence",
);

const SLOT = createHash("sha1").update(ROOT).digest().readUInt16BE(0) % 100;
const WEB_PORTS = [3700, 3799];
const API_PORTS = [8700, 8799];
const DB_NAME = `kame_apply_verify_${createHash("sha1").update(ROOT).digest("hex").slice(0, 8)}`;
export const LOCAL_DB = {
  owner: "postgresql+asyncpg://kame_apply:kame_apply_local_only@127.0.0.1:5442/",
  app: "postgresql+asyncpg://kame_apply_app:kame_apply_app_local_only@127.0.0.1:5442/",
};
const TEST_USER = { email: "verify@example.com", name: "Verify Tester" };
const WIDTHS = {
  320: 568,
  375: 812,
  414: 896,
  768: 1024,
  820: 1180,
  1024: 768,
  1280: 900,
  1440: 900,
  1920: 1080,
  2560: 1440,
};
const WIDTH_LIST = Object.keys(WIDTHS).join("|");
const BASE_ENV_KEYS = ["PATH", "HOME", "USER", "LOGNAME", "SHELL", "TMPDIR", "LANG", "LC_ALL"];

const HELP = `verify-kame-apply: run this worktree's Kame Apply on local data and drive it like a user.
Each command prints one JSON object; "ok": false exits 1 with "error" and "hint".

Usage: node .agent/skills/verify-kame-apply/control.mjs <command> [args] [--flags] [--] [text]

  up                   local Docker services, this worktree's own database (${DB_NAME}),
                       migrations, the test user, then the API (${API_PORTS.join("-")}) and web
                       (${WEB_PORTS.join("-")}); never reads .env. Can take minutes: a second up waits
  doctor               read-only: our processes and ports, API ready, web serves our API,
                       migrations at head, test user present
  login                sign in on /login as ${TEST_USER.email}
  open <path>          go to a path on this worktree's web origin, e.g. open /tracks
                       --width ${WIDTH_LIST}, --theme light|dark (both stay until changed)
  snapshot             accessibility tree: roles and names for click and fill
  click <role> <name>  e.g. click button "New search" (exact name, else a unique substring)
                       --nth <n> picks the nth exact match, e.g. click button More --nth 2
  fill <label> <text>  e.g. fill "What role are you looking for?" "Cook, chef"
  press <keys>         e.g. press Escape
  wait-settle          wait until requests finish and the layout stops moving
  console              console errors, page errors and failed requests since the last command
  screenshot           PNG after the layout settles, outside the worktree:
                       ${EVIDENCE_ROOT}/kame-apply-<pr|local>/<head>/<name>.png
                       --name <a-z0-9->, --width and --theme <as open>, --pr <n>, --full
  down                 stop what this worktree's up started (PID, start time and folder
                       checked); keeps Docker, the database and the evidence

Use -- before text that starts with --, e.g. fill Notes -- "--not a flag".
`;

const COMMANDS = {
  up: { arity: [0, 0] },
  doctor: { arity: [0, 0] },
  down: { arity: [0, 0] },
  login: { arity: [0, 0] },
  open: { arity: [1, 1], flags: { width: "value", theme: "value" } },
  snapshot: { arity: [0, 0] },
  click: { arity: [2, 2], flags: { nth: "value" } },
  fill: { arity: [2, 2] },
  press: { arity: [1, 1] },
  "wait-settle": { arity: [0, 0] },
  console: { arity: [0, 0] },
  screenshot: {
    arity: [0, 0],
    flags: { name: "value", width: "value", theme: "value", pr: "value", full: "boolean" },
  },
};

class CliError extends Error {
  constructor(message, hint) {
    super(message);
    this.hint = hint;
  }
}
const fail = (message, hint = "run control.mjs --help") => {
  throw new CliError(message, hint);
};

export function parseArgs(argv) {
  const [command, ...rest] = argv;
  if (!command || ["--help", "-h", "help"].includes(command)) {
    return { command: "help", args: [], flags: {} };
  }
  const spec = COMMANDS[command];
  if (!spec) fail(`unknown command "${command}"`);
  const args = [];
  const flags = {};
  for (let i = 0; i < rest.length; i++) {
    if (rest[i] === "--") {
      args.push(...rest.slice(i + 1));
      break;
    }
    if (!rest[i].startsWith("--")) {
      args.push(rest[i]);
      continue;
    }
    const [key, inline] = rest[i].slice(2).split(/=(.*)/s);
    const kind = spec.flags?.[key];
    if (!kind) fail(`${command} does not take --${key}`);
    if (kind === "boolean") {
      if (inline !== undefined) fail(`--${key} takes no value`);
      flags[key] = true;
      continue;
    }
    const value = inline ?? rest[++i];
    if (value === undefined || value === "" || (inline === undefined && value.startsWith("--"))) {
      fail(`--${key} needs a value`);
    }
    flags[key] = value;
  }
  const [min, max] = spec.arity;
  if (args.length < min || args.length > max) {
    fail(
      `${command} takes ${min === max ? min : `${min} to ${max}`} argument(s), got ${args.length}`,
    );
  }
  if (command === "open" && !args[0].startsWith("/")) {
    fail(`open takes a path like /tracks, got "${args[0]}"`);
  }
  if ("width" in flags) {
    flags.width = Number(flags.width);
    if (!WIDTHS[flags.width]) fail(`--width must be one of ${WIDTH_LIST}`);
  }
  if ("theme" in flags && !["light", "dark"].includes(flags.theme)) {
    fail("--theme must be light or dark");
  }
  if ("name" in flags && !/^[a-z0-9][a-z0-9-]{0,63}$/.test(flags.name)) {
    fail("--name must be lowercase letters, digits and dashes (at most 64)");
  }
  if ("pr" in flags && !/^[1-9]\d{0,6}$/.test(flags.pr)) fail("--pr must be a PR number");
  if ("nth" in flags) {
    if (!/^[1-9]\d?$/.test(flags.nth)) fail("--nth must be 1 to 99");
    flags.nth = Number(flags.nth);
  }
  return { command, args, flags };
}

export function sameOrigin(target, base) {
  try {
    return new URL(target, base).origin === new URL(base).origin;
  } catch {
    return false;
  }
}

const inside = (dir, file) => {
  const relative = path.relative(dir, file);
  return relative !== "" && !relative.startsWith("..") && !path.isAbsolute(relative);
};

export function evidencePath({ root, worktree, folder, head, name }) {
  if (!/^kame-apply-(local|[1-9]\d*)$/.test(folder) || !/^[0-9a-f]{12}$/.test(head)) {
    fail(`bad evidence folder ${folder}/${head}`);
  }
  const file = path.resolve(root, folder, head, `${name}.png`);
  if (!inside(root, file)) fail(`${file} is outside ${root}`);
  if (inside(worktree, file)) {
    fail(
      `${file} is inside the worktree`,
      "media is never committed: keep it under the evidence folder",
    );
  }
  return file;
}

export function ownedBy(record, live) {
  return (
    Number.isInteger(record?.pid) &&
    record.pid > 0 &&
    Boolean(record.start) &&
    live.start === record.start &&
    live.cwd === record.cwd
  );
}

export const readPassword = (source) =>
  source.match(/^export const PASSWORD = "([^"]+)";$/m)?.[1] ??
  fail("e2e/helpers.ts has no PASSWORD", "the e2e helper changed: update readPassword");

const sh = (cmd, args, opts = {}) =>
  execFileSync(cmd, args, { cwd: ROOT, stdio: "pipe", ...opts })
    .toString()
    .trim();

function attempt(fn) {
  try {
    return fn();
  } catch {
    return null;
  }
}

const probe = (cmd, args, opts) => attempt(() => sh(cmd, args, opts)) ?? "";

const liveProc = (pid) => ({
  start: probe("ps", ["-o", "lstart=", "-p", `${pid}`]),
  cwd: probe("lsof", ["-a", "-p", `${pid}`, "-d", "cwd", "-Fn"]).match(/^n(.*)$/m)?.[1],
});
const owned = (record) => Boolean(record?.pid) && ownedBy(record, liveProc(record.pid));
const pgidOf = (pid) => Number(probe("ps", ["-o", "pgid=", "-p", `${pid}`]));
export const listenerArgs = (port) => ["-nP", `-iTCP@127.0.0.1:${port}`, "-sTCP:LISTEN", "-t"];
export const nuxtArgs = (port) => [
  "dev",
  "--host",
  "127.0.0.1",
  "--port",
  `${port}`,
  "--dotenv",
  "/dev/null",
];
const listener = (port) => Number(probe("lsof", listenerArgs(port)).split("\n")[0]) || null;
const portHolder = (record) => {
  const pid = listener(record.port);
  return { pid, ours: Boolean(pid) && pgidOf(pid) === record.pid };
};
const head = () => sh("git", ["rev-parse", "--short=12", "HEAD"]);
const dirty = () => sh("git", ["status", "--porcelain"]).length > 0;
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function alive(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    return error.code === "EPERM";
  }
}

function signalGroup(pid, signal) {
  try {
    process.kill(-pid, signal);
  } catch (error) {
    if (error.code !== "ESRCH") throw error;
  }
}

async function waitFor(check, ms, every = 500) {
  for (const deadline = Date.now() + ms; Date.now() < deadline;) {
    const value = await check();
    if (value) return value;
    await sleep(every);
  }
  return null;
}

const readState = () => {
  try {
    return JSON.parse(fs.readFileSync(STATE_FILE, "utf8"));
  } catch (error) {
    if (error.code === "ENOENT") return null;
    if (error instanceof SyntaxError) return { phase: "starting" };
    throw error;
  }
};

export const sameRun = (now, state) =>
  now?.phase === "ready" && now.web?.pid === state.web.pid && now.web.start === state.web.start;

function publish(state) {
  if (!sameRun(readState(), state)) return false;
  writeState(state);
  return true;
}

function writeState(state) {
  const tmp = `${STATE_FILE}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, `${JSON.stringify(state, null, 2)}\n`);
  fs.renameSync(tmp, STATE_FILE);
  return true;
}

function baseEnv(extra, source = process.env) {
  const env = Object.fromEntries(
    BASE_ENV_KEYS.filter((key) => source[key]).map((key) => [key, source[key]]),
  );
  return { ...env, ...extra };
}

export const dockerEnv = (host, source) =>
  baseEnv({ DOCKER_HOST: host, COMPOSE_DISABLE_ENV_FILE: "true" }, source);

export function localDockerHost(host) {
  if (!host.startsWith("unix:///")) {
    fail(
      `Docker points at ${host || "no endpoint"}, not a local socket`,
      "switch to a local Docker context (docker context use desktop-linux or default), then up",
    );
  }
  return host;
}

let dockerHost;
const localDocker = () => {
  dockerHost ??= localDockerHost(
    probe("docker", ["context", "inspect", "--format", "{{.Endpoints.docker.Host}}"], {
      env: baseEnv(),
    }),
  );
  return dockerEnv(dockerHost);
};

function apiEnv(api, web) {
  const env = {
    ENVIRONMENT: "local",
    DATABASE_URL: LOCAL_DB.app + DB_NAME,
    MIGRATION_DATABASE_URL: LOCAL_DB.owner + DB_NAME,
    AUTH_RATE_LIMIT_ENABLED: "false",
    SCHEDULER_ENABLED: "false",
  };
  if (api && web) {
    Object.assign(env, {
      API_BASE_URL: api,
      WEB_BASE_URL: web,
      CORS_ORIGINS: JSON.stringify([web]),
    });
  }
  return baseEnv(env);
}

const psql = (db, sql) =>
  sh("docker", [
    ...COMPOSE,
    "exec",
    "-T",
    "postgres",
    "psql",
    "-U",
    "kame_apply",
    "-v",
    "ON_ERROR_STOP=1",
    "-Atq",
    "-d",
    db,
    "-c",
    sql,
  ], { env: localDocker() });

function ensureDatabase() {
  const exists = psql("postgres", `select 1 from pg_database where datname = '${DB_NAME}'`);
  if (!exists) psql("postgres", `create database ${DB_NAME} owner kame_apply`);
  psql(
    DB_NAME,
    `grant connect on database ${DB_NAME} to kame_apply_app, kame_apply_ro;
     grant usage on schema public to kame_apply_app, kame_apply_ro;
     alter default privileges for role kame_apply in schema public
       grant select, insert, update, delete on tables to kame_apply_app;
     alter default privileges for role kame_apply in schema public
       grant usage, select on sequences to kame_apply_app;
     alter default privileges for role kame_apply in schema public
       grant select on tables to kame_apply_ro;`,
  );
  return exists ? "reused" : "created";
}

const testUserRows = () =>
  Number(psql(DB_NAME, `select count(*) from users where email = '${TEST_USER.email}'`));

const ALEMBIC = `
import json, sys
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
cfg = Config(sys.argv[2])
cfg.set_main_option("script_location", sys.argv[3])
if sys.argv[1] == "upgrade":
    command.upgrade(cfg, "head")
else:
    print(json.dumps(ScriptDirectory.from_config(cfg).get_heads()))
`;

const alembic = (action) =>
  sh(
    "uv",
    [
      "run",
      ...(action === "heads" ? ["--no-sync"] : []),
      "--project",
      API_DIR,
      "python",
      "-c",
      ALEMBIC,
      action,
      path.join(API_DIR, "alembic.ini"),
      path.join(API_DIR, "migrations"),
    ],
    { cwd: RUN_DIR, env: { ...apiEnv(), PYTHONPATH: API_DIR } },
  );

function migrationsAtHead() {
  const heads = (JSON.parse(attempt(() => alembic("heads")) ?? "[]")).sort();
  const current = (attempt(() => psql(DB_NAME, "select version_num from alembic_version")) ?? "")
    .split("\n")
    .filter(Boolean)
    .sort();
  return { ok: heads.length > 0 && heads.join() === current.join(), heads, current };
}

function portFree(port) {
  return new Promise((resolve) => {
    const server = net.createServer();
    server.once("error", () => resolve(false));
    server.listen(port, "127.0.0.1", () => server.close(() => resolve(true)));
  });
}

async function pickPorts() {
  for (let i = 0; i < 100; i++) {
    const offset = (SLOT + i) % 100;
    const web = WEB_PORTS[0] + offset;
    const api = API_PORTS[0] + offset;
    if ((await portFree(web)) && (await portFree(api))) return { web, api };
  }
  fail(`no free port pair in ${WEB_PORTS.join("-")} / ${API_PORTS.join("-")}`);
}

async function spawnTracked(name, cmd, args, { cwd, env }) {
  const out = fs.openSync(path.join(DIR, `${name}.log`), "w");
  const child = spawn(cmd, args, { cwd, env, detached: true, stdio: ["ignore", out, out] });
  fs.closeSync(out);
  const error = await new Promise((resolve) => {
    child.once("spawn", () => resolve(null));
    child.once("error", resolve);
  });
  if (error) fail(`${name} did not start: ${error.message}`, `check that ${cmd} is installed`);
  child.unref();
  return { pid: child.pid, start: liveProc(child.pid).start, cwd: fs.realpathSync(cwd) };
}

async function request(url, init) {
  try {
    const res = await fetch(url, { ...init, signal: AbortSignal.timeout(10_000) });
    return { status: res.status, headers: res.headers, body: await res.text() };
  } catch {
    return { status: 0, headers: new Headers(), body: "" };
  }
}

async function servedApiBase(webOrigin) {
  const page = await request(`${webOrigin}/login`);
  return { status: page.status, apiBase: page.body.match(/apiBase:"([^"]*)"/)?.[1] ?? "" };
}

async function apiReady(apiOrigin) {
  const res = await request(`${apiOrigin}/readyz`);
  return res.status === 200 && res.body.includes('"ready"');
}

async function corsAllows(apiOrigin, webOrigin) {
  const res = await request(`${apiOrigin}/api/v1/auth/login`, {
    method: "OPTIONS",
    headers: { Origin: webOrigin, "Access-Control-Request-Method": "POST" },
  });
  return res.headers.get("access-control-allow-origin") === webOrigin;
}

async function ensureTestUser(apiOrigin) {
  const password = readPassword(fs.readFileSync(path.join(ROOT, "e2e/helpers.ts"), "utf8"));
  const post = (route, body) =>
    request(`${apiOrigin}/api/v1/auth/${route}`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });
  if (!testUserRows()) {
    const created = await post("register", { ...TEST_USER, password });
    if (created.status !== 201)
      fail(`registering ${TEST_USER.email} got ${created.status}`, "read .local/verify/api.log");
  }
  const login = await post("login", { email: TEST_USER.email, password });
  if (login.status !== 200)
    fail(`${TEST_USER.email} cannot sign in (${login.status})`, "read .local/verify/api.log");
  if (testUserRows() !== 1)
    fail(`the API did not write ${TEST_USER.email} to ${DB_NAME}`, "run down");
}

async function healthy(state) {
  if (!owned(state.api) || !owned(state.web)) return false;
  const served = await servedApiBase(state.web.origin);
  return (await apiReady(state.api.origin)) && served.apiBase === state.api.origin;
}

async function stopRecorded(state) {
  const stopped = [];
  const skipped = [];
  for (const name of ["browser", "web", "api"]) {
    const record = state?.[name];
    if (!record?.pid) continue;
    if (!owned(record)) {
      skipped.push({
        name,
        pid: record.pid,
        reason: "not the process up started (gone or PID reused)",
      });
      continue;
    }
    signalGroup(record.pid, "SIGTERM");
    if (!(await waitFor(() => !alive(record.pid), 10_000, 200))) signalGroup(record.pid, "SIGKILL");
    stopped.push({ name, pid: record.pid });
  }
  return { stopped, skipped };
}

async function claim() {
  const me = {
    pid: process.pid,
    start: liveProc(process.pid).start,
    cwd: fs.realpathSync(process.cwd()),
  };
  for (const deadline = Date.now() + 15 * 60_000; Date.now() < deadline;) {
    try {
      fs.writeFileSync(STATE_FILE, JSON.stringify({ phase: "starting", owner: me }), {
        flag: "wx",
      });
      return me;
    } catch (error) {
      if (error.code !== "EEXIST") throw error;
    }
    const state = readState();
    if (state?.phase === "ready") return state;
    if (state?.owner && !owned(state.owner)) {
      await stopRecorded(state);
      const now = readState();
      if (now?.owner?.pid === state.owner.pid && now.owner.start === state.owner.start) {
        fs.rmSync(STATE_FILE, { force: true });
      }
      continue;
    }
    await sleep(1000);
  }
  fail("another up has been starting for 15 minutes", "read .local/verify/*.log, then run down");
}

async function up() {
  fs.mkdirSync(RUN_DIR, { recursive: true });
  const claimed = await claim();
  if (claimed.phase === "ready") {
    if (await healthy(claimed)) return { ok: true, reused: true, ...summary(claimed) };
    fail("an earlier up is recorded but its API or web is not answering", "run down, then up");
  }
  const state = { phase: "starting", owner: claimed, db: DB_NAME };
  const abort = async () => {
    await stopRecorded(state);
    fs.rmSync(STATE_FILE, { force: true });
  };
  const onSignal = () => abort().finally(() => process.exit(130));
  process.once("SIGINT", onSignal);
  process.once("SIGTERM", onSignal);
  try {
    for (const dir of [
      path.join(ROOT, "node_modules/@playwright/test"),
      path.join(WEB_DIR, "node_modules/.bin/nuxt"),
      path.join(ROOT, ".venv"),
    ]) {
      if (!fs.existsSync(dir))
        fail(
          `${path.relative(ROOT, dir)} is missing`,
          "run pnpm install && uv sync --all-packages",
        );
    }
    sh("pnpm", ["run", "dev:docker"], { env: localDocker() });
    state.database = ensureDatabase();
    alembic("upgrade");
    const ports = await pickPorts();
    const apiOrigin = `http://127.0.0.1:${ports.api}`;
    const webOrigin = `http://127.0.0.1:${ports.web}`;
    const uvicorn = [
      "run",
      "--project",
      API_DIR,
      "uvicorn",
      "app.main:app",
      "--app-dir",
      API_DIR,
      "--host",
      "127.0.0.1",
      "--port",
      `${ports.api}`,
      "--reload",
      "--reload-dir",
      path.join(API_DIR, "app"),
    ];
    state.api = {
      ...(await spawnTracked("api", "uv", uvicorn, { cwd: RUN_DIR, env: apiEnv(apiOrigin, webOrigin) })),
      port: ports.api,
      origin: apiOrigin,
    };
    writeState(state);
    const running = (name) =>
      owned(state[name]) || fail(`the ${name} process exited`, `read .local/verify/${name}.log`);
    const holdsPort = (name) => {
      const { pid, ours } = portHolder(state[name]);
      if (!ours) {
        fail(
          `port ${state[name].port} is answered by pid ${pid ?? "none"}, not the ${name} this up started`,
          "another checkout took the port: run down, then up",
        );
      }
    };
    if (!(await waitFor(async () => running("api") && apiReady(apiOrigin), 180_000))) {
      fail(`${apiOrigin}/readyz is not ready after 3 minutes`, "read .local/verify/api.log");
    }
    holdsPort("api");
    await ensureTestUser(apiOrigin);
    const webEnv = baseEnv({ NUXT_PUBLIC_API_BASE: apiOrigin, NUXT_PUBLIC_SENTRY_DSN: "" });
    state.web = {
      ...(await spawnTracked("web", path.join(WEB_DIR, "node_modules/.bin/nuxt"), nuxtArgs(ports.web), {
        cwd: WEB_DIR,
        env: webEnv,
      })),
      port: ports.web,
      origin: webOrigin,
    };
    writeState(state);
    const served = await waitFor(
      async () => {
        running("web");
        const result = await servedApiBase(webOrigin);
        return result.status === 200 && result;
      },
      300_000,
      1000,
    );
    if (!served)
      fail(`${webOrigin}/login did not answer in 5 minutes`, "read .local/verify/web.log");
    holdsPort("web");
    if (served.apiBase !== apiOrigin) {
      fail(`the web app calls "${served.apiBase}", not ${apiOrigin}`, "refusing a non-local API");
    }
    if (!(await corsAllows(apiOrigin, webOrigin)))
      fail(`the API does not allow ${webOrigin}`, "read .local/verify/api.log");
    const { page, errors } = await connect(state);
    await goto(page, "/login", webOrigin, 180_000);
    Object.assign(state, { phase: "ready", head: head() });
    const warmup = drain(state, errors);
    writeState(state);
    return { ok: true, reused: false, ...summary(state), database: state.database, warmup };
  } catch (error) {
    await abort();
    throw error;
  } finally {
    process.off("SIGINT", onSignal);
    process.off("SIGTERM", onSignal);
  }
}

const summary = (state) => ({
  web: state.web.origin,
  api: state.api.origin,
  db: `${state.db} on 127.0.0.1:5442`,
  user: TEST_USER.email,
  logs: DIR,
});

async function doctor() {
  const state = readState();
  if (state?.phase !== "ready") fail("nothing ready for this worktree", "run up");
  const served = await servedApiBase(state.web.origin);
  const migrations = migrationsAtHead();
  const portOwner = (name) => {
    const { pid, ours } = portHolder(state[name]);
    return [
      `${name} port`,
      ours,
      `${state[name].port}: listener ${pid ?? "none"}, group ${state[name].pid}`,
    ];
  };
  const postgres = attempt(() => psql(state.db, "select 1"));
  const users = attempt(testUserRows);
  const checks = [
    [
      "local postgres",
      postgres === "1",
      postgres === "1"
        ? `${state.db} on 127.0.0.1:5442`
        : "Docker Postgres is down: run pnpm run dev:docker",
    ],
    ["api process", owned(state.api), `pid ${state.api.pid} started by up`],
    ["web process", owned(state.web), `pid ${state.web.pid} started by up`],
    portOwner("api"),
    portOwner("web"),
    ["api ready", await apiReady(state.api.origin), `GET ${state.api.origin}/readyz`],
    [
      "web uses our api",
      served.status === 200 && served.apiBase === state.api.origin,
      `GET /login -> ${served.status}, apiBase "${served.apiBase}"`,
    ],
    [
      "migrations at head",
      migrations.ok,
      `heads ${migrations.heads.join(",") || "?"}, ${state.db} at ${migrations.current.join(",") || "nothing"}`,
    ],
    ["test user", users === 1, `${TEST_USER.email} in ${state.db}: ${users ?? "unreadable"}`],
  ].map(([name, ok, detail]) => ({ name, ok, detail }));
  return {
    ok: checks.every((c) => c.ok),
    web: state.web.origin,
    head: head(),
    upHead: state.head,
    dirty: dirty(),
    checks,
  };
}

async function down() {
  const state = readState();
  if (!state) return { ok: true, stopped: [], note: "nothing recorded for this worktree" };
  if (state.phase === "starting" && state.owner && owned(state.owner)) {
    fail(`up (pid ${state.owner.pid}) is still starting`, "wait for it to finish, then run down");
  }
  const result = await stopRecorded(state);
  fs.rmSync(STATE_FILE, { force: true });
  fs.rmSync(PROFILE, { recursive: true, force: true });
  return {
    ok: true,
    ...result,
    left: ["Docker services (shared)", `database ${DB_NAME}`, EVIDENCE_ROOT],
  };
}

async function connect(state, save = writeState) {
  const { chromium } = await import("@playwright/test");
  const width = state.width ?? 1280;
  if (owned(state.browser) && !state.browser.cdpPort) await stopRecorded({ browser: state.browser });
  if (!owned(state.browser) || !state.browser.cdpPort) {
    const portFile = path.join(PROFILE, "DevToolsActivePort");
    fs.rmSync(portFile, { force: true });
    const flags = [
      "--headless=new",
      "--remote-debugging-port=0",
      "--no-first-run",
      "--no-default-browser-check",
      `--window-size=${width},${WIDTHS[width]}`,
      `--user-data-dir=${PROFILE}`,
      "about:blank",
    ];
    if (!fs.existsSync(chromium.executablePath())) {
      fail(
        `Playwright Chromium is missing at ${chromium.executablePath()}`,
        "agents never run playwright install: ask Mike to install the Playwright browsers",
      );
    }
    state.browser = await spawnTracked("browser", chromium.executablePath(), flags, {
      cwd: DIR,
      env: baseEnv(),
    });
    const keep = () => {
      if (save(state)) return;
      signalGroup(state.browser.pid, "SIGTERM");
      fail("this run was taken down while the command ran", "run up");
    };
    keep();
    const cdpPort = await waitFor(
      () => fs.existsSync(portFile) && Number(fs.readFileSync(portFile, "utf8").split("\n")[0]),
      20_000,
      200,
    );
    if (!cdpPort) fail("headless Chrome did not start", "read .local/verify/browser.log, run down");
    state.browser.cdpPort = cdpPort;
    keep();
  }
  const browser = await chromium.connectOverCDP(`http://127.0.0.1:${state.browser.cdpPort}`);
  const context = browser.contexts()[0];
  const page = context.pages()[0] ?? (await context.newPage());
  const cdp = await context.newCDPSession(page);
  const { windowId } = await cdp.send("Browser.getWindowForTarget");
  await cdp.send("Browser.setWindowBounds", {
    windowId,
    bounds: { width, height: WIDTHS[width] },
  });
  await page.setViewportSize({ width, height: WIDTHS[width] });
  await page.emulateMedia({ colorScheme: state.theme ?? "light" });
  const inflight = new Set();
  page.on("request", (r) => r.resourceType() !== "eventsource" && inflight.add(r));
  page.on("requestfinished", (r) => inflight.delete(r));
  page.on("requestfailed", (r) => inflight.delete(r));
  return { page, inflight, errors: await errorFeed(context, page) };
}

export async function errorFeed(context, page) {
  const events = [];
  const session = await context.newCDPSession(page);
  session.on("Runtime.consoleAPICalled", (e) => {
    if (["error", "assert"].includes(e.type)) {
      const text = e.args.map((a) => a.value ?? a.description ?? "").join(" ");
      events.push({ type: "console", text, ts: e.timestamp });
    }
  });
  session.on("Runtime.exceptionThrown", (e) => {
    const d = e.exceptionDetails;
    events.push({ type: "pageerror", text: d.exception?.description ?? d.text, ts: e.timestamp });
  });
  session.on("Log.entryAdded", ({ entry }) => {
    if (entry.level === "error")
      events.push({ type: entry.source, text: entry.text, url: entry.url, ts: entry.timestamp });
  });
  page.on("requestfailed", (request) => {
    const text = request.failure()?.errorText ?? "request failed";
    events.push({ type: "requestfailed", text, url: request.url(), ts: Date.now() });
  });
  await session.send("Runtime.enable");
  await session.send("Log.enable");
  return events;
}

export function drain(state, events) {
  const after = state.errorsAfter ?? 0;
  const fresh = events.filter((e) => e.ts > after);
  state.errorsAfter = Math.max(after, ...events.map((e) => e.ts));
  return fresh.map(({ ts, ...e }) => ({ ...e, at: new Date(ts).toISOString() }));
}

function assertOrigin(page, origin) {
  if (!sameOrigin(page.url(), origin))
    fail(`the page is on ${page.url()}, not ${origin}`, "run open <path> or login");
}

async function layoutSignature(page) {
  try {
    return await page.evaluate(async () => {
      await document.fonts.ready;
      const moving = document
        .getAnimations()
        .some((a) => a.playState === "running" && a.effect?.getTiming().iterations !== Infinity);
      return moving
        ? null
        : `${location.href}|${document.documentElement.scrollHeight}|${document.body.innerText.length}`;
    });
  } catch {
    return null;
  }
}

async function settle(page, inflight) {
  await page.waitForLoadState("load");
  for (let i = 0, stable = 0, last = null; i < 300; i++) {
    await sleep(100);
    const signature = inflight.size ? null : await layoutSignature(page);
    stable = signature && signature === last ? stable + 1 : 0;
    if (stable >= 5) return true;
    last = signature;
  }
  return false;
}

async function locate(build, what, nth) {
  if (nth) {
    const count = await build(true).count();
    if (count < nth) fail(`${count} elements match ${what} exactly, not ${nth}`, "run snapshot");
    return build(true).nth(nth - 1);
  }
  for (const exact of [true, false]) {
    const count = await build(exact).count();
    if (count === 1) return build(exact);
    if (count > 1)
      fail(`${count} elements match ${what}`, "run snapshot; use a longer name or --nth <n>");
  }
  fail(`no ${what} on this page`, "run snapshot to see roles and accessible names");
}

async function goto(page, target, origin, timeout = 30_000) {
  if (!sameOrigin(target, origin)) fail(`${target} leaves ${origin}`);
  const response = await page.goto(new URL(target, origin).href, { waitUntil: "load", timeout });
  await page.waitForSelector("html[data-hydrated]", { state: "attached", timeout });
  return response?.status();
}

async function signIn(page, origin) {
  await page.context().clearCookies();
  if (sameOrigin(page.url(), origin)) await page.evaluate(() => localStorage.clear());
  const status = await goto(page, "/login", origin);
  if (new URL(page.url()).pathname !== "/login")
    fail("/login redirected after the session was cleared");
  const password = readPassword(fs.readFileSync(path.join(ROOT, "e2e/helpers.ts"), "utf8"));
  await page.getByLabel("Email").fill(TEST_USER.email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.waitForURL((u) => u.pathname !== "/login", { timeout: 30_000 });
  return { status, user: TEST_USER.email };
}

async function act(command, args, flags, state, page) {
  const origin = state.web.origin;
  if (command === "open") return { status: await goto(page, args[0], origin) };
  if (command === "login") return signIn(page, origin);
  if (command === "console") return {};
  assertOrigin(page, origin);
  if (command === "click") {
    const target = await locate(
      (exact) => page.getByRole(args[0], { name: args[1], exact }),
      `${args[0]} "${args[1]}"`,
      flags.nth,
    );
    await target.click({ timeout: 10_000 });
  }
  if (command === "fill") {
    const by = (exact) =>
      page.getByLabel(args[0], { exact }).or(page.getByPlaceholder(args[0], { exact }));
    await (await locate(by, `field "${args[0]}"`)).fill(args[1], { timeout: 10_000 });
  }
  if (command === "press") await page.keyboard.press(args[0]);
  return {};
}

async function drive(command, args, flags) {
  const state = readState();
  if (state?.phase !== "ready") fail("nothing ready for this worktree", "run up");
  for (const name of ["api", "web"]) {
    if (!owned(state[name]) || !portHolder(state[name]).ours) {
      fail(`the ${name} this up started no longer answers port ${state[name].port}`, "run down, then up");
    }
  }
  if (flags.width) state.width = flags.width;
  if (flags.theme) state.theme = flags.theme;
  const { page, inflight, errors } = await connect(state, publish);
  const finish = async () => {
    await sleep(50);
    const context = {
      url: page.url(),
      viewport: page.viewportSize(),
      theme: state.theme ?? "light",
      errors: drain(state, errors),
    };
    publish(state);
    return context;
  };
  try {
    const result = { ok: true, ...(await act(command, args, flags, state, page)) };
    if (command === "console") return { ...result, ...(await finish()) };
    result.settled = await settle(page, inflight);
    if (!result.settled) result.pending = [...inflight].slice(0, 5).map((r) => r.url());
    assertOrigin(page, state.web.origin);
    if (command === "snapshot") result.snapshot = await page.locator("body").ariaSnapshot();
    if (command === "screenshot") {
      refuseUnsettled(result);
      Object.assign(result, await capture(page, flags, state.theme ?? "light"));
    }
    return { ...result, ...(await finish()) };
  } catch (error) {
    error.context = await finish();
    throw error;
  }
}

export function refuseUnsettled({ settled, pending = [] }) {
  if (settled) return;
  fail(
    `the page did not settle (${pending.join(", ") || "layout still moving"}), so nothing was captured`,
    "run wait-settle, then screenshot",
  );
}

export function shotName({ path: pathname, width, theme, name }) {
  if (name) return name;
  const slug = pathname
    .replace(/[^a-z0-9]+/gi, "-")
    .replace(/^-|-$/g, "")
    .toLowerCase();
  return `${slug || "today"}${theme === "dark" ? "-dark" : ""}-${width}`;
}

async function capture(page, flags, theme) {
  const width = page.viewportSize().width;
  const commit = head();
  const file = evidencePath({
    root: EVIDENCE_ROOT,
    worktree: ROOT,
    folder: `kame-apply-${flags.pr ?? "local"}`,
    head: commit,
    name: shotName({ path: new URL(page.url()).pathname, width, theme, name: flags.name }),
  });
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const resolved = fs.realpathSync(path.dirname(file));
  if (!inside(fs.realpathSync(EVIDENCE_ROOT), resolved) || inside(ROOT, resolved)) {
    fail(`${file} resolves to ${resolved}, outside ${EVIDENCE_ROOT} or inside the worktree`);
  }
  await page.screenshot({ path: file, fullPage: Boolean(flags.full) });
  return { file, width, theme, head: commit, dirty: dirty() };
}

async function main(argv) {
  let command = argv[0];
  let result;
  try {
    const parsed = parseArgs(argv);
    command = parsed.command;
    if (command === "help") {
      process.stdout.write(HELP);
      return 0;
    }
    const handler = { up, doctor, down }[command] ?? drive;
    result = await handler(command, parsed.args, parsed.flags);
  } catch (error) {
    const message = stripVTControlCharacters(error.message).slice(0, 1500);
    result = {
      ok: false,
      error: message,
      hint: error.hint ?? "run control.mjs doctor",
      ...error.context,
    };
  }
  process.stdout.write(`${JSON.stringify({ command, ...result }, null, 2)}\n`);
  return result.ok ? 0 : 1;
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === SELF) {
  main(process.argv.slice(2)).then((code) => process.stdout.write("", () => process.exit(code)));
}
