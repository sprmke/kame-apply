import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import http from "node:http";
import os from "node:os";
import fs from "node:fs";
import path from "node:path";
import { describe, it } from "node:test";
import { fileURLToPath } from "node:url";
import {
  LOCAL_DB,
  dockerEnv,
  drain,
  errorFeed,
  evidencePath,
  listenerArgs,
  localDockerHost,
  nuxtArgs,
  ownedBy,
  parseArgs,
  shotName,
  readPassword,
  refuseUnsettled,
  sameOrigin,
  sameRun,
} from "./control.mjs";

const CONTROL = fileURLToPath(new URL("./control.mjs", import.meta.url));
const ROOT = path.resolve(path.dirname(CONTROL), "../../..");
const run = (...argv) => spawnSync(process.execPath, [CONTROL, ...argv], { encoding: "utf8" });

describe("parseArgs", () => {
  it("parses commands, arguments and flags", () => {
    assert.equal(parseArgs([]).command, "help");
    assert.equal(parseArgs(["--help"]).command, "help");
    assert.deepEqual(parseArgs(["click", "button", "New search"]), {
      command: "click",
      args: ["button", "New search"],
      flags: {},
    });
    assert.deepEqual(
      parseArgs(["screenshot", "--width", "375", "--name", "today-375", "--full"]).flags,
      {
        width: 375,
        name: "today-375",
        full: true,
      },
    );
    assert.deepEqual(parseArgs(["screenshot", "--width=768", "--pr=12"]).flags, {
      width: 768,
      pr: "12",
    });
    assert.deepEqual(parseArgs(["open", "/tracks?view=all"]).args, ["/tracks?view=all"]);
    assert.deepEqual(parseArgs(["click", "button", "More", "--nth", "2"]).flags, { nth: 2 });
    for (const width of [320, 820, 1440, 2560]) {
      assert.equal(parseArgs(["open", "/", "--width", `${width}`]).flags.width, width);
    }
    for (const theme of ["light", "dark"]) {
      assert.equal(parseArgs(["open", "/", "--theme", theme]).flags.theme, theme);
      assert.equal(parseArgs(["screenshot", "--theme", theme]).flags.theme, theme);
    }
  });

  it("treats everything after -- as text", () => {
    assert.deepEqual(parseArgs(["fill", "Notes", "--", "--help"]).args, ["Notes", "--help"]);
    assert.deepEqual(parseArgs(["press", "--", "--"]).args, ["--"]);
  });

  for (const [argv, error] of [
    [["deploy"], /unknown command/],
    [["fill", "Email", "--help"], /does not take --help/],
    [["open", "/tracks", "--full"], /does not take --full/],
    [["click", "button"], /takes 2 argument/],
    [["up", "extra"], /takes 0 argument/],
    [["open", "https://example.com"], /path like \/tracks/],
    [["screenshot", "--width"], /--width needs a value/],
    [["screenshot", "--width", "--full"], /--width needs a value/],
    [["screenshot", "--name="], /--name needs a value/],
    [["screenshot", "--full=yes"], /takes no value/],
    [["screenshot", "--width", "1000"], /--width must be one of 320\|375/],
    [["screenshot", "--name", "../x"], /--name must be/],
    [["open", "/", "--theme", "system"], /--theme must be light or dark/],
    [["screenshot", "--name", "Today"], /--name must be/],
    [["screenshot", "--pr", "12; rm"], /PR number/],
    [["click", "button", "More", "--nth", "0"], /--nth must be/],
    [["fill", "Email", "x", "--nth", "1"], /does not take --nth/],
  ]) {
    it(`rejects ${JSON.stringify(argv)}`, () => assert.throws(() => parseArgs(argv), error));
  }
});

describe("sameOrigin", () => {
  const base = "http://127.0.0.1:3721";
  it("accepts paths on the same origin", () => {
    assert.equal(sameOrigin("/tracks", base), true);
    assert.equal(sameOrigin(`${base}/jobs?x=1`, base), true);
  });

  it("refuses everything that leaves the origin", () => {
    for (const target of [
      "//evil.example/x",
      "/\\evil.example",
      "https://127.0.0.1:3721/",
      "http://127.0.0.1:37210/",
      "http://127.0.0.1:372/",
      "http://localhost:3721/",
      "javascript:alert(1)",
      "http://[",
    ]) {
      assert.equal(sameOrigin(target, base), false, target);
    }
  });
});

describe("evidencePath", () => {
  const root = "/home/me/kame-ops/state/evidence";
  const worktree = "/home/me/orca/workspaces/kame-apply/x";
  const base = {
    root,
    worktree,
    folder: "kame-apply-local",
    head: "df500fcca3a0",
    name: "today-375",
  };

  it("builds <root>/<folder>/<head>/<name>.png", () => {
    assert.equal(evidencePath(base), `${root}/kame-apply-local/df500fcca3a0/today-375.png`);
    assert.equal(
      evidencePath({ ...base, folder: "kame-apply-33" }),
      `${root}/kame-apply-33/df500fcca3a0/today-375.png`,
    );
  });

  it("refuses paths outside the evidence root or inside the worktree", () => {
    assert.throws(() => evidencePath({ ...base, name: "../../../../etc/x" }), /outside/);
    assert.throws(
      () => evidencePath({ ...base, folder: "../kame-apply-local" }),
      /bad evidence folder/,
    );
    assert.throws(() => evidencePath({ ...base, head: "HEAD" }), /bad evidence folder/);
    assert.throws(
      () => evidencePath({ ...base, root: `${worktree}/.local/evidence` }),
      /inside the worktree/,
    );
  });
});

describe("ownedBy", () => {
  const record = { pid: 4242, start: "Mon Dec 21 06:20:44 2026", cwd: "/w/.local/verify/run" };
  it("accepts only the same PID, start time and folder", () => {
    assert.equal(ownedBy(record, { start: record.start, cwd: record.cwd }), true);
    assert.equal(ownedBy(record, { start: "Mon Dec 21 07:00:00 2026", cwd: record.cwd }), false);
    assert.equal(ownedBy(record, { start: record.start, cwd: "/elsewhere" }), false);
    assert.equal(ownedBy(record, { start: "", cwd: undefined }), false);
    assert.equal(ownedBy({ ...record, start: "" }, { start: "", cwd: record.cwd }), false);
    assert.equal(ownedBy({ ...record, pid: -1 }, { start: record.start, cwd: record.cwd }), false);
    assert.equal(ownedBy(null, { start: record.start, cwd: record.cwd }), false);
  });
});

describe("sameRun", () => {
  const web = { pid: 4242, start: "Mon Dec 21 06:20:44 2026" };
  it("lets a command publish state only while its run still owns the record", () => {
    assert.equal(sameRun({ phase: "ready", web }, { web }), true);
    assert.equal(sameRun(null, { web }), false);
    assert.equal(sameRun({ phase: "starting" }, { web }), false);
    assert.equal(sameRun({ phase: "ready", web: { ...web, pid: 4343 } }, { web }), false);
    assert.equal(sameRun({ phase: "ready", web: { ...web, start: "Tue" } }, { web }), false);
  });
});

describe("process arguments", () => {
  it("looks up only the loopback IPv4 listener", () => {
    assert.deepEqual(listenerArgs(3721), ["-nP", "-iTCP@127.0.0.1:3721", "-sTCP:LISTEN", "-t"]);
  });

  it("gives every Docker command the local endpoint and no Compose .env", () => {
    const source = { PATH: "/bin", DOCKER_HOST: "tcp://far:2375", DOCKER_CONTEXT: "far" };
    assert.deepEqual(dockerEnv("unix:///run/docker.sock", source), {
      PATH: "/bin",
      DOCKER_HOST: "unix:///run/docker.sock",
      COMPOSE_DISABLE_ENV_FILE: "true",
    });
  });

  it("accepts only a local Docker socket", () => {
    assert.equal(localDockerHost("unix:///run/docker.sock"), "unix:///run/docker.sock");
    for (const host of ["tcp://far:2375", "ssh://me@far", "npipe:////./pipe/docker", ""]) {
      assert.throws(() => localDockerHost(host), /not a local socket/);
    }
  });

  it("keeps nuxt dev off every .env file", () => {
    const args = nuxtArgs(3721);
    assert.deepEqual(args.slice(args.indexOf("--dotenv"), args.indexOf("--dotenv") + 2), [
      "--dotenv",
      "/dev/null",
    ]);
    assert.deepEqual(args.slice(0, 5), ["dev", "--host", "127.0.0.1", "--port", "3721"]);
  });
});

describe("shotName", () => {
  it("names a capture by path, theme and width, ending in the width for the evidence table", () => {
    assert.equal(shotName({ path: "/tracks/new", width: 375, theme: "light" }), "tracks-new-375");
    assert.equal(shotName({ path: "/", width: 1440, theme: "dark" }), "today-dark-1440");
    assert.equal(shotName({ path: "/", width: 375, theme: "dark", name: "mine" }), "mine");
  });
});

describe("refuseUnsettled", () => {
  it("lets a settled page through and refuses an unsettled one with what is still open", () => {
    assert.doesNotThrow(() => refuseUnsettled({ settled: true }));
    assert.throws(
      () => refuseUnsettled({ settled: false, pending: ["http://127.0.0.1:8721/api/v1/tracks"] }),
      /did not settle \(http:\/\/127\.0\.0\.1:8721\/api\/v1\/tracks\), so nothing was captured/,
    );
    assert.throws(() => refuseUnsettled({ settled: false }), /layout still moving/);
  });
});

describe("single sources", () => {
  it("reads the test password from e2e/helpers.ts", () => {
    const source = fs.readFileSync(path.join(ROOT, "e2e/helpers.ts"), "utf8");
    assert.ok(readPassword(source).length >= 10);
    assert.throws(() => readPassword("export const OTHER = 1;"), /no PASSWORD/);
  });

  it("uses the API's own local database credentials", () => {
    for (const url of Object.values(LOCAL_DB)) assert.match(url, /@127\.0\.0\.1:5442\/$/);
    const config = fs.readFileSync(path.join(ROOT, "apps/api/app/core/config.py"), "utf8");
    assert.ok(config.includes(`"${LOCAL_DB.app}kame_apply"`), "database_url default changed");
    assert.ok(
      config.includes(`"${LOCAL_DB.owner}kame_apply"`),
      "migration_database_url default changed",
    );
  });
});

describe("CLI", () => {
  it("prints help with exit 0 and a JSON error with exit 1", () => {
    const help = run("--help");
    assert.equal(help.status, 0);
    assert.match(help.stdout, /Usage: node \.agent\/skills\/verify-kame-apply\/control\.mjs/);
    const bad = run("deploy");
    assert.equal(bad.status, 1);
    assert.deepEqual(
      { command: "deploy", ok: false },
      (({ command, ok }) => ({ command, ok }))(JSON.parse(bad.stdout)),
    );
  });
});

describe("errorFeed", () => {
  it("reports a request the network failed, with its URL and reason", async (t) => {
    const { chromium } = await import("@playwright/test");
    if (!fs.existsSync(chromium.executablePath())) return t.skip("no Playwright Chromium here");
    const server = http.createServer((_, res) => res.end("<p>page</p>")).listen(0, "127.0.0.1");
    await new Promise((resolve) => server.once("listening", resolve));
    const origin = `http://127.0.0.1:${server.address().port}`;
    let browser;
    try {
      browser = await chromium.launch();
      const context = await browser.newContext();
      const page = await context.newPage();
      const errors = await errorFeed(context, page);
      await page.route("**/api/broken", (route) => route.abort("connectionrefused"));
      await page.goto(`${origin}/`);
      await page.evaluate(() => fetch("/api/broken").catch(() => null));
      const failed = drain({}, errors).filter((e) => e.type === "requestfailed");
      assert.deepEqual(failed.map(({ text, url }) => ({ text, url })), [
        { text: "net::ERR_CONNECTION_REFUSED", url: `${origin}/api/broken` },
      ]);
    } finally {
      try {
        await browser?.close();
      } finally {
        server.close();
      }
    }
  });

  it("reports an error the page logged while no command was connected", async (t) => {
    const { chromium } = await import("@playwright/test");
    if (!fs.existsSync(chromium.executablePath())) return t.skip("no Playwright Chromium here");
    const server = http.createServer((_, res) => res.end("<p>page</p>")).listen(0, "127.0.0.1");
    await new Promise((resolve) => server.once("listening", resolve));
    const profile = fs.mkdtempSync(path.join(os.tmpdir(), "verify-kame-apply-test-"));
    const chrome = spawn(
      chromium.executablePath(),
      ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "about:blank"],
      { stdio: "ignore" },
    );
    const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
    const command = async () => {
      let port;
      for (const deadline = Date.now() + 20_000; !port; ) {
        if (chrome.exitCode !== null || chrome.signalCode !== null || Date.now() > deadline) throw new Error("Chrome did not start");
        await sleep(100);
        port = Number(
          fs.readFileSync(path.join(profile, "DevToolsActivePort"), { flag: "a+" }).toString().split("\n")[0],
        );
      }
      const browser = await chromium.connectOverCDP(`http://127.0.0.1:${port}`);
      const context = browser.contexts()[0];
      const page = context.pages()[0];
      return { browser, page, errors: await errorFeed(context, page) };
    };
    try {
      const state = {};
      const first = await command();
      await first.page.goto(`http://127.0.0.1:${server.address().port}/`);
      await first.page.evaluate(() => setTimeout(() => console.error("late error"), 300));
      assert.deepEqual(drain(state, first.errors), []);
      await first.browser.close();
      await sleep(800);
      const second = await command();
      await sleep(200);
      assert.deepEqual(
        drain(state, second.errors).map((e) => e.text),
        ["late error"],
      );
      assert.deepEqual(drain(state, second.errors), []);
      await second.browser.close();
    } finally {
      chrome.kill("SIGTERM");
      server.close();
      await sleep(300);
      fs.rmSync(profile, { recursive: true, force: true });
    }
  });
});
