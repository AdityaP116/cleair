import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const apiSrc = fs.readFileSync(path.resolve("apps/web/api.js"), "utf8").replace(/\bexport\s+/g, "");
const sandbox = {
  window: { location: { hostname: "localhost" } },
  sessionStorage: { getItem: () => null, setItem: () => {}, removeItem: () => {} },
  localStorage: { getItem: () => null, setItem: () => {}, removeItem: () => {} },
  fetch: async () => { throw new Error("unexpected global fetch"); },
  console,
  _fetchJsonWithFallback: null,
};
vm.runInNewContext(`${apiSrc}\nthis._fetchJsonWithFallback = _fetchJsonWithFallback;`, sandbox);
const { _fetchJsonWithFallback } = sandbox;

test("_fetchJsonWithFallback returns JSON on 200 application/json", async () => {
  const mockFetch = async () => ({
    ok: true,
    status: 200,
    headers: { get: () => "application/json" },
    json: async () => ({ aqi: 42 }),
  });
  const res = await _fetchJsonWithFallback("/v1/air/current", () => ({ aqi: 99 }), mockFetch);
  assert.deepEqual(res, { aqi: 42 });
});

test("_fetchJsonWithFallback uses fallback on wrong content-type", async () => {
  const mockFetch = async () => ({
    ok: true,
    status: 200,
    headers: { get: () => "text/html" },
    json: async () => { throw new Error("Should not parse HTML"); },
  });
  const res = await _fetchJsonWithFallback("/v1/air/current", () => ({ fallback: true }), mockFetch);
  assert.deepEqual(res, { fallback: true });
});

test("_fetchJsonWithFallback uses fallback on network error", async () => {
  const mockFetch = async () => { throw new TypeError("Failed to fetch"); };
  const res = await _fetchJsonWithFallback("/v1/air/current", () => ({ fallback: "net" }), mockFetch);
  assert.deepEqual(res, { fallback: "net" });
});

test("_fetchJsonWithFallback uses fallback on non-OK HTTP status", async () => {
  const mockFetch = async () => ({
    ok: false,
    status: 503,
    headers: { get: () => "application/json" },
  });
  const res = await _fetchJsonWithFallback("/v1/air/current", () => ({ fallback: 503 }), mockFetch);
  assert.deepEqual(res, { fallback: 503 });
});
