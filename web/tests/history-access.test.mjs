import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { before, beforeEach, test } from "node:test";
import { PGlite } from "@electric-sql/pglite";

const MIGRATIONS = new URL("../../supabase/migrations/", import.meta.url);
const ALICE = "aaaaaaaa-0000-4000-8000-000000000000";
const BOB = "bbbbbbbb-0000-4000-8000-000000000000";
const ANALYSIS = "11111111-0000-4000-8000-000000000000";

// The parts of a Supabase database that the migrations build on.
const SUPABASE = `
  create role anon; create role authenticated;
  create schema auth; create schema storage;
  create table auth.users (id uuid primary key);
  create function auth.uid() returns uuid language sql stable
    as $$ select nullif(current_setting('request.user_id', true), '')::uuid $$;
  create table storage.buckets (id text primary key, name text, public boolean, file_size_limit bigint, allowed_mime_types text[]);
  create table storage.objects (bucket_id text, name text);
  alter table storage.objects enable row level security;
  create function storage.foldername(name text) returns text[] language sql immutable
    as $$ select (string_to_array(name, '/'))[1:array_length(string_to_array(name, '/'), 1) - 1] $$;
  grant usage on schema public, auth, storage to anon, authenticated;
  grant all on storage.objects to anon, authenticated;
  alter default privileges in schema public grant all on tables to anon, authenticated;
  insert into auth.users values ('${ALICE}'), ('${BOB}');
`;

let db;

function as(user, sql) {
  return db.transaction(async (tx) => {
    await tx.exec(`set local role ${user ? "authenticated" : "anon"}; set local request.user_id = '${user ?? ""}'`);
    return tx.query(sql);
  });
}

function addAnalysis(user) {
  return as(
    user,
    `insert into analyses (id, file_name, lines_read, incident_count, alert_count, severity, result)
     values ('${ANALYSIS}', 'auth.log', 38, 2, 9, 'critical', '{}')`,
  );
}

before(async () => {
  db = new PGlite();
  await db.exec(SUPABASE);
  for (const file of (await readdir(MIGRATIONS)).sort()) {
    await db.exec(await readFile(new URL(file, MIGRATIONS), "utf8"));
  }
});

beforeEach(() => db.exec("delete from analyses; delete from storage.objects"));

test("a user reads their own analysis, with its path in their own folder", async () => {
  await addAnalysis(ALICE);
  const { rows } = await as(ALICE, "select user_id, file_path from analyses");
  assert.deepEqual(rows, [{ user_id: ALICE, file_path: `${ALICE}/${ANALYSIS}.log` }]);
});

test("another user can neither read nor delete it", async () => {
  await addAnalysis(ALICE);
  assert.equal((await as(BOB, "select * from analyses")).rows.length, 0);
  await as(BOB, "delete from analyses");
  assert.equal((await as(ALICE, "select * from analyses")).rows.length, 1);
});

test("a user cannot save an analysis for someone else or change a saved one", async () => {
  await assert.rejects(
    as(
      BOB,
      `insert into analyses (id, user_id, file_name, lines_read, incident_count, alert_count, result)
       values ('${ANALYSIS}', '${ALICE}', 'x', 1, 0, 0, '{}')`,
    ),
    /permission denied/,
  );
  await addAnalysis(ALICE);
  await assert.rejects(as(ALICE, "update analyses set file_name = 'x'"), /permission denied/);
});

test("visitors without a login have no access", async () => {
  await assert.rejects(as(null, "select * from analyses"), /permission denied/);
  await assert.rejects(addAnalysis(null), /permission denied/);
});

test("log files are private to their owner", async () => {
  const addFile = (user, folder) =>
    as(user, `insert into storage.objects values ('logs', '${folder}/${ANALYSIS}.log')`);
  await addFile(ALICE, ALICE);
  await assert.rejects(addFile(BOB, ALICE), /row-level security/);
  await assert.rejects(addFile(null, ALICE), /row-level security/);
  assert.equal((await as(BOB, "select * from storage.objects")).rows.length, 0);
  assert.equal((await as(null, "select * from storage.objects")).rows.length, 0);
  await as(BOB, "delete from storage.objects");
  assert.equal((await as(ALICE, "select * from storage.objects")).rows.length, 1);
  assert.equal((await db.query("select public from storage.buckets where id = 'logs'")).rows[0].public, false);
});

test("deleting an account deletes its analyses", async () => {
  await addAnalysis(BOB);
  await db.exec(`delete from auth.users where id = '${BOB}'`);
  assert.equal((await db.query("select * from analyses")).rows.length, 0);
  await db.exec(`insert into auth.users values ('${BOB}')`);
});

const addReview = (user) =>
  as(user, `insert into ai_reviews (analysis_id, model, review) values ('${ANALYSIS}', 'groq', '{}')`);

test("an AI review is private to the owner of its analysis", async () => {
  await addAnalysis(ALICE);
  await assert.rejects(addReview(BOB), /row-level security/);
  await assert.rejects(addReview(null), /permission denied/);
  await addReview(ALICE);
  assert.equal((await as(ALICE, "select * from ai_reviews")).rows.length, 1);
  assert.equal((await as(BOB, "select * from ai_reviews")).rows.length, 0);
  await assert.rejects(as(null, "select * from ai_reviews"), /permission denied/);
  await assert.rejects(as(ALICE, `update ai_reviews set review = '{"a":1}'`), /permission denied/);
});

test("deleting an analysis deletes its AI reviews", async () => {
  await addAnalysis(ALICE);
  await addReview(ALICE);
  await as(ALICE, "delete from analyses");
  assert.equal((await db.query("select * from ai_reviews")).rows.length, 0);
});

const addDecision = (user, decision = "approved") =>
  as(
    user,
    `insert into response_decisions (analysis_id, action, decision) values ('${ANALYSIS}', 'block_ip:203.0.113.7', '${decision}')`,
  );

test("a response decision is private to the owner of its analysis", async () => {
  await addAnalysis(ALICE);
  await assert.rejects(addDecision(BOB), /row-level security/);
  await assert.rejects(addDecision(null), /permission denied/);
  await assert.rejects(addDecision(ALICE, "applied"), /check constraint/);
  await addDecision(ALICE);
  assert.equal((await as(BOB, "select * from response_decisions")).rows.length, 0);
  await as(BOB, "delete from response_decisions");
  assert.equal((await as(ALICE, "select * from response_decisions")).rows.length, 1);
  await assert.rejects(as(null, "select * from response_decisions"), /permission denied/);
});

test("a decision is changed by deleting it, and goes away with its analysis", async () => {
  await addAnalysis(ALICE);
  await addDecision(ALICE);
  await assert.rejects(as(ALICE, "update response_decisions set decision = 'rejected'"), /permission denied/);
  await as(ALICE, "delete from response_decisions");
  await addDecision(ALICE, "rejected");
  await as(ALICE, "delete from analyses");
  assert.equal((await db.query("select * from response_decisions")).rows.length, 0);
});
