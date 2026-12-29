import assert from "node:assert/strict";
import { test } from "node:test";
import { buildCsv } from "../src/lib/report.ts";

const alert = {
  rule_id: "D1",
  title: "SQL injection",
  severity: "high",
  technique: "T1190",
  tactic: "Initial Access",
  src_ip: null,
  users: ["ali", "root"],
  lines: "4-6",
  reason: 'said "hi", then left',
  first_seen: "2026-12-22T10:00:00",
};

test("the CSV has one quoted row per alert", () => {
  const [headings, row, ...rest] = buildCsv({ incidents: [{ id: "INC-001", alerts: [alert] }] }).split("\r\n");
  assert.equal(headings.split(",").length, 11);
  assert.match(row, /^"INC-001","SQL injection",.*"","ali, root",.*"said ""hi"", then left"$/);
  assert.equal(rest.length, 0);
});

test("text from a log cannot become a spreadsheet formula", () => {
  const csv = buildCsv({ incidents: [{ id: "INC-001", alerts: [{ ...alert, users: ['=HYPERLINK("x")'] }] }] });
  assert.ok(csv.includes(`"'=HYPERLINK(""x"")"`));
});
