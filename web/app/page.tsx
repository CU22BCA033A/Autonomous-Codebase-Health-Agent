"use client";

import { useRef, useState } from "react";
import type { Case, FixPlan, ScanEvent } from "@/lib/types";

const VERDICT_LABEL: Record<Case["verdict"], string> = {
  "auto-fixed": "AUTO-FIX ELIGIBLE",
  "needs-review": "NEEDS REVIEW",
  "low-priority": "LOW PRIORITY",
};

const EXAMPLE_REPOS = ["OWASP/NodeGoat", "expressjs/express", "lodash/lodash"];

export default function Home() {
  const [repo, setRepo] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [phaseMessage, setPhaseMessage] = useState<string | null>(null);
  const [repoLabel, setRepoLabel] = useState<string | null>(null);
  const [cases, setCases] = useState<Case[]>([]);
  const [fixPlans, setFixPlans] = useState<FixPlan[]>([]);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [done, setDone] = useState(false);
  const startedAtRef = useRef<string | null>(null);

  async function startScan(repoValue: string) {
    if (!repoValue.trim() || loading) return;
    setRepo(repoValue);
    setLoading(true);
    setError(null);
    setPhaseMessage(null);
    setRepoLabel(null);
    setCases([]);
    setFixPlans([]);
    setWarnings([]);
    setDone(false);
    startedAtRef.current = new Date().toISOString();

    try {
      const res = await fetch("/api/scan", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ repo: repoValue.trim() }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({ error: `Request failed (${res.status})` }));
        throw new Error(data.error || `Request failed (${res.status})`);
      }
      if (!res.body) throw new Error("No response body from server.");

      let sawTerminalEvent = false;
      for await (const event of readNdjson(res.body)) {
        switch (event.type) {
          case "repo":
            setRepoLabel(event.repo);
            break;
          case "phase":
            setPhaseMessage(event.message);
            break;
          case "case":
            setCases((prev) => [...prev, event.case]);
            break;
          case "fixplan":
            setFixPlans((prev) => [...prev, event.fixPlan]);
            break;
          case "warning":
            setWarnings((prev) => [...prev, event.message]);
            break;
          case "done":
            sawTerminalEvent = true;
            setDone(true);
            setPhaseMessage(null);
            break;
          case "error":
            sawTerminalEvent = true;
            throw new Error(event.message);
        }
      }

      if (!sawTerminalEvent) {
        throw new Error(
          "The connection ended before the scan finished — likely a timeout. Try a smaller repo, or fewer " +
            "findings if you control this deployment (DOCKET_MAX_FINDINGS env var).",
        );
      }
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }

  function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    startScan(repo);
  }

  function downloadReport(format: "json" | "markdown") {
    const label = repoLabel ?? repo;
    const blob =
      format === "json"
        ? new Blob([JSON.stringify({ repo: label, startedAt: startedAtRef.current, cases, fixPlans, warnings }, null, 2)], {
            type: "application/json",
          })
        : new Blob([renderMarkdown(label, cases, fixPlans, warnings)], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `docket-${(label ?? "report").replace(/[^a-z0-9]+/gi, "-")}.${format === "json" ? "json" : "md"}`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const groups = {
    "needs-review": cases.filter((c) => c.verdict === "needs-review"),
    "auto-fixed": cases.filter((c) => c.verdict === "auto-fixed"),
    "low-priority": cases.filter((c) => c.verdict === "low-priority"),
  };

  return (
    <main>
      <h1 className="wordmark">Docket</h1>
      <p className="tagline">Every finding gets a verdict — not just a list.</p>

      <form onSubmit={onSubmit}>
        <input
          type="text"
          placeholder="owner/repo or a github.com URL"
          value={repo}
          onChange={(e) => setRepo(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !repo.trim()}>
          {loading ? "Scanning…" : "Scan"}
        </button>
      </form>

      <div className="chips">
        {EXAMPLE_REPOS.map((example) => (
          <button
            key={example}
            type="button"
            className="chip"
            disabled={loading}
            onClick={() => startScan(example)}
          >
            {example}
          </button>
        ))}
      </div>

      {loading && (
        <div className="status-strip">
          <span className="pulse-dot" />
          <span className="status-text" key={phaseMessage}>
            {phaseMessage ?? "Starting…"}
          </span>
        </div>
      )}

      {error && <div className="error">{error}</div>}

      {warnings.length > 0 && (
        <div className="warnings">
          <strong>Warnings</strong>
          <ul>
            {warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      {(cases.length > 0 || done) && (
        <>
          <div className="summary-row">
            <p className="summary">
              {repoLabel ?? repo} — {cases.length} case(s): {groups["needs-review"].length} need review,{" "}
              {groups["auto-fixed"].length} auto-fix eligible, {groups["low-priority"].length} low priority.
            </p>
            {done && cases.length > 0 && (
              <div className="export-buttons">
                <button type="button" className="export-btn" onClick={() => downloadReport("markdown")}>
                  Export .md
                </button>
                <button type="button" className="export-btn" onClick={() => downloadReport("json")}>
                  Export .json
                </button>
              </div>
            )}
          </div>

          {done && cases.length === 0 && <p className="empty">No findings this run — clean sweep.</p>}

          {(["needs-review", "auto-fixed", "low-priority"] as const).map((verdict) =>
            groups[verdict].length > 0 ? (
              <section key={verdict}>
                <h2>{VERDICT_LABEL[verdict]}</h2>
                {groups[verdict].map((c) => (
                  <CaseCard key={c.id} c={c} fixPlan={fixPlans.find((p) => p.caseId === c.id)} />
                ))}
              </section>
            ) : null,
          )}
        </>
      )}
    </main>
  );
}

function CaseCard({ c, fixPlan }: { c: Case; fixPlan?: FixPlan }) {
  return (
    <div className={`case verdict-${c.verdict}`}>
      <span className={`verdict-badge verdict-${c.verdict}`}>{VERDICT_LABEL[c.verdict]}</span>
      <h3>{c.title}</h3>
      <div className="meta">
        {c.package && (
          <div>
            {c.package.name}@{c.package.version} ({c.package.ecosystem})
            {c.package.fixedVersion ? ` → fixed in ${c.package.fixedVersion}` : ""}
          </div>
        )}
        {c.file && (
          <div>
            {c.file.path}:{c.file.line}
          </div>
        )}
        <div>
          reachable={String(c.reachable)} blastRadius={c.blastRadius} confidence={c.confidence}
        </div>
      </div>
      <details open>
        <summary>Reasoning</summary>
        <ul className="reasoning">
          {c.reasoning.map((line, i) => (
            <li key={i}>{line}</li>
          ))}
        </ul>
      </details>
      {fixPlan && (
        <div className="fixplan">
          <strong>[DRY RUN] Fix proposal</strong> — branch <code>{fixPlan.branchName}</code>
          <br />
          {fixPlan.summary}
          <br />
          Test: <code>{fixPlan.testCommand}</code>
          <pre>{fixPlan.diffPreview}</pre>
        </div>
      )}
    </div>
  );
}

/** Parses a ReadableStream of NDJSON (one ScanEvent per line) incrementally. */
async function* readNdjson(body: ReadableStream<Uint8Array>): AsyncGenerator<ScanEvent> {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  try {
    while (true) {
      const { done: streamDone, value } = await reader.read();
      if (streamDone) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      for (const line of lines) {
        if (!line.trim()) continue;
        try {
          yield JSON.parse(line) as ScanEvent;
        } catch {
          // Skip a line that didn't parse rather than killing the whole stream over it.
        }
      }
    }
    if (buffer.trim()) {
      try {
        yield JSON.parse(buffer) as ScanEvent;
      } catch {
        // Trailing partial line with no newline — ignore.
      }
    }
  } finally {
    reader.releaseLock();
  }
}

function renderMarkdown(repo: string, cases: Case[], fixPlans: FixPlan[], warnings: string[]): string {
  const lines: string[] = [`# Docket report — ${repo}`, ""];
  if (warnings.length > 0) {
    lines.push("## Warnings", "", ...warnings.map((w) => `- ${w}`), "");
  }
  for (const verdict of ["needs-review", "auto-fixed", "low-priority"] as const) {
    const group = cases.filter((c) => c.verdict === verdict);
    if (group.length === 0) continue;
    lines.push(`## ${VERDICT_LABEL[verdict]}`, "");
    for (const c of group) {
      lines.push(`### ${c.title}`, "");
      if (c.package) {
        lines.push(
          `- Package: \`${c.package.name}@${c.package.version}\` (${c.package.ecosystem})` +
            (c.package.fixedVersion ? ` → fixed in \`${c.package.fixedVersion}\`` : ""),
        );
      }
      if (c.file) lines.push(`- Location: \`${c.file.path}:${c.file.line}\``);
      lines.push(`- reachable=${c.reachable} blastRadius=${c.blastRadius} confidence=${c.confidence}`, "");
      lines.push("**Reasoning:**", "");
      for (const r of c.reasoning) lines.push(`- ${r}`);
      const plan = fixPlans.find((p) => p.caseId === c.id);
      if (plan) {
        lines.push(
          "",
          `**[DRY RUN] Fix proposal** — branch \`${plan.branchName}\``,
          "",
          plan.summary,
          "",
          `Test: \`${plan.testCommand}\``,
          "",
          "```diff",
          plan.diffPreview,
          "```",
        );
      }
      lines.push("");
    }
  }
  return lines.join("\n");
}
