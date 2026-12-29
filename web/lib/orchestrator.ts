import { fetchRepo, parseRepoInput } from "./repoFetch";
import { runDependencyAuditor } from "./subagents/dependencyAuditor";
import { runCodeScanner } from "./subagents/codeScanner";
import { runTriageJudge } from "./subagents/triageJudge";
import { runFixer } from "./subagents/fixer";
import { MAX_AUTOFIX_PER_RUN, MAX_FINDINGS_PER_RUN } from "./config";
import type { Case, RawFinding, ScanEvent } from "./types";

/**
 * Same shape as the CLI's orchestrator.ts (thin dispatch, deterministic
 * caps) but adapted for one bounded HTTP request/response instead of a
 * long-running terminal process: fetches the repo fresh (no persistent
 * disk between requests), runs every phase with a per-finding try/catch so
 * one bad Groq call degrades to a safe default instead of failing the
 * whole scan, and always cleans up the extracted tarball.
 *
 * Reports progress through `emit` as it happens (phase changes, each case
 * the moment it's triaged, each warning) rather than returning one big
 * object at the end — the API route turns these into an NDJSON stream so
 * the UI can show real progress instead of a fake timer.
 */
export async function runScan(repoInput: string, emit: (event: ScanEvent) => void): Promise<void> {
  const { owner, repo, ref } = parseRepoInput(repoInput);

  emit({ type: "phase", phase: "fetching", message: `Fetching ${owner}/${repo}…` });
  const fetched = await fetchRepo(owner, repo, ref);
  emit({ type: "repo", repo: `${owner}/${repo}@${fetched.ref}` });

  try {
    emit({ type: "phase", phase: "dependency-audit", message: "Auditing dependencies against OSV.dev…" });
    let dependencyFindings: RawFinding[] = [];
    try {
      dependencyFindings = await runDependencyAuditor(fetched.dir);
    } catch (err) {
      emit({ type: "warning", message: `Dependency Auditor failed: ${(err as Error).message}` });
    }

    emit({ type: "phase", phase: "code-scan", message: "Reading source for risk patterns…" });
    let codeFindings: RawFinding[] = [];
    try {
      codeFindings = await runCodeScanner(fetched.dir);
    } catch (err) {
      emit({ type: "warning", message: `Code Scanner failed: ${(err as Error).message}` });
    }

    let allFindings: RawFinding[] = [...dependencyFindings, ...codeFindings];
    if (allFindings.length > MAX_FINDINGS_PER_RUN) {
      emit({
        type: "warning",
        message:
          `Capping triage to ${MAX_FINDINGS_PER_RUN} of ${allFindings.length} findings (free-tier budget). ` +
          `Increase DOCKET_MAX_FINDINGS if you have headroom.`,
      });
      allFindings = allFindings.slice(0, MAX_FINDINGS_PER_RUN);
    }

    emit({
      type: "phase",
      phase: "triage",
      message: `Triaging ${allFindings.length} finding(s) — reachability, blast radius, confidence…`,
    });
    const cases: Case[] = [];
    for (const finding of allFindings) {
      let triaged: Case;
      try {
        triaged = await runTriageJudge(fetched.dir, finding);
      } catch (err) {
        emit({
          type: "warning",
          message: `Triage failed for "${finding.title}": ${(err as Error).message} — defaulting to needs-review.`,
        });
        triaged = {
          id: finding.id,
          source: finding.source,
          advisoryId: finding.advisoryId,
          package: finding.package,
          file: finding.file,
          reachable: false,
          blastRadius: "high",
          confidence: "low",
          verdict: "needs-review",
          reasoning: [
            "Triage Judge failed to complete — defaulting to needs-review per the low-confidence rule rather than guessing.",
            `Error: ${(err as Error).message}`,
          ],
          detectedAt: new Date().toISOString(),
          title: finding.title,
        };
      }
      cases.push(triaged);
      emit({ type: "case", case: triaged });
    }

    const eligible = cases.filter((c) => c.verdict === "auto-fixed");
    const capped = eligible.slice(0, MAX_AUTOFIX_PER_RUN);
    if (capped.length > 0) {
      emit({ type: "phase", phase: "fixer", message: `Proposing ${capped.length} fix(es)…` });
    }
    for (const c of capped) {
      try {
        emit({ type: "fixplan", fixPlan: await runFixer(fetched.dir, c) });
      } catch (err) {
        emit({ type: "warning", message: `Fixer failed for "${c.title}": ${(err as Error).message}` });
      }
    }

    emit({ type: "done", finishedAt: new Date().toISOString() });
  } finally {
    await fetched.cleanup();
  }
}
