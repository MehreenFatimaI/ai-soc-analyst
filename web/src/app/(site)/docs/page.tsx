import type { Metadata } from "next";
import { Article } from "@/components/site/article";
import { DataTable } from "@/components/ui/data-table";

export const metadata: Metadata = { title: "Documentation" };

const RULES = [
  ["D1", "Brute-force login: 5 or more failures, less than 10 minutes apart", "Medium", "T1110"],
  ["D2", "SQL injection", "High", "T1190"],
  ["D3", "Path traversal", "High", "T1190"],
  ["D4", "Command injection", "High", "T1190"],
  ["D5", "Cross-site scripting", "Medium", "T1190"],
  ["D6", "Sensitive file probe, such as .env, .git and backups", "Medium", "T1595.003"],
  ["D7", "Attack tool user-agent, such as sqlmap or nikto", "Medium", "T1595.002"],
  ["D8", "Web directory scanning: 20 or more 4xx responses", "Medium", "T1595.003"],
  ["D9", "Login succeeded after brute force", "High", "T1078"],
  ["D10", "Root shell opened with sudo", "Medium", "T1548.003"],
  ["D11", "Local account created or made admin", "High", "T1136.001"],
];

export default function DocsPage() {
  return (
    <Article
      eyebrow="How it decides"
      title="Documentation"
      intro="What TraceWard AI reads, what it looks for and how it decides what is serious."
    >
      <h2 id="supported-logs">Supported logs</h2>
      <p>
        Nginx and Apache access logs, and Linux authentication logs, as .log or .txt files. One file may contain both
        kinds. Lines that cannot be read are counted and shown, not hidden.
      </p>
      <h2 id="detection-rules">Detection rules</h2>
      <DataTable headings={["Rule", "Finds", "Severity", "MITRE ATT&CK"]}>
        {RULES.map(([id, finds, severity, technique]) => (
          <tr key={id}>
            <td className="font-mono text-ocean">{id}</td>
            <td>{finds}</td>
            <td>{severity}</td>
            <td className="font-mono">{technique}</td>
          </tr>
        ))}
      </DataTable>
      <h2 id="severity">Incidents and severity</h2>
      <p>
        Alerts that share a source address are joined into one incident. A sudo alert joins too when its user has just
        logged in through a suspicious login. An incident becomes critical when a high-severity alert spans three or
        more attack stages.
      </p>
      <h2>What the AI does</h2>
      <p>
        It explains an incident, cites its references and suggests actions in order. It may lower a severity by one
        level at most and cannot close a high-severity incident as a false alarm. Detection works without it.
      </p>
    </Article>
  );
}
