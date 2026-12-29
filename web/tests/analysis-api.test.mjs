import assert from "node:assert/strict";
import { afterEach, test } from "node:test";

process.env.ANALYSIS_API_URL = "https://api.test/";
process.env.ANALYSIS_API_KEY = "shared-key";
process.env.NEXT_PUBLIC_SUPABASE_URL = "https://accounts.test";
process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY = "publishable";
const { forwardToAi } = await import("../src/lib/analysis-api.ts");

const realFetch = globalThis.fetch;
afterEach(() => {
  globalThis.fetch = realFetch;
});

function stubFetch(loggedIn) {
  const calls = [];
  globalThis.fetch = async (url, options) => {
    calls.push({ url, authorization: options.headers.authorization ?? options.headers.Authorization });
    if (url.startsWith("https://accounts.test")) return new Response("{}", { status: loggedIn ? 200 : 401 });
    return Response.json([{ name: "groq" }]);
  };
  return calls;
}

const request = () => new Request("https://site.test/api/ai/models", { headers: { authorization: "Bearer user" } });

test("the Python API gets the shared key, never the login of the user", async () => {
  const calls = stubFetch(true);
  const response = await forwardToAi(request(), "/v1/models");

  assert.equal(response.status, 200);
  assert.deepEqual(calls[1], { url: "https://api.test/v1/models", authorization: "Bearer shared-key" });
  assert.doesNotMatch(await response.text(), /shared-key/);
});

test("a visitor who is not logged in never reaches the Python API", async () => {
  const calls = stubFetch(false);

  assert.equal((await forwardToAi(request(), "/v1/models")).status, 401);
  assert.equal(calls.length, 1);
});
