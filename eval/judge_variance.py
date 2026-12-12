"""Judge variance on the calibration set: repeated faithfulness calls per item (decision 74).

Verdict 0 is the cached judgement the main report used; verdicts 1..N are fresh calls, each kept
in its own cache file so an interrupted run resumes. Writes
eval/reports/<date>_<sha>_<config hash>_judge-variance.{md,json}, which the gate never reads.
"""

import datetime as dt
import json
import sys
from collections import Counter
from statistics import mean

from aneel_rag.config.settings import PROJECT_ROOT, config_hash, load_config
from eval.metrics import agreement
from eval.ragas_metrics import CACHE_DIR, JudgeCache
from eval.run_eval import REPORTS, JudgeContext, load_calibration, load_eval_config
from eval.runtime import git_state

VARIANCE_CACHE = PROJECT_ROOT / "data" / "cache" / "judge_variance"


def repeated_scores(judge, cache: JudgeCache, items: list[dict], context, repeats: int):
    VARIANCE_CACHE.mkdir(parents=True, exist_ok=True)
    out, new_calls = {}, 0
    for item in items:
        contexts = context.for_texts(item["contexts"])
        key = JudgeCache.key(item["question"], item["answer"], contexts, judge.cache_id)
        scores = [cache.judge(judge, item["question"], item["answer"], contexts)["faithfulness"]]
        for r in range(1, repeats + 1):
            path = VARIANCE_CACHE / f"{key}_r{r}.json"
            if not path.exists():
                score = judge.score_faithfulness(item["question"], item["answer"], contexts)
                path.write_text(json.dumps({"id": item["id"], "faithfulness": score}) + "\n")
                new_calls += 1
            scores.append(json.loads(path.read_text("utf-8"))["faithfulness"])
        out[item["id"]] = scores
        print(f"{item['id']}: {scores}", flush=True)
    return out, new_calls


def summarize(items: list[dict], scores: dict[str, list[float]], threshold: float, ecfg) -> dict:
    human = [bool(i["faithful"]) for i in items]
    verdicts = [[s >= threshold for s in scores[i["id"]]] for i in items]
    runs = len(verdicts[0])
    cal = ecfg.calibration
    per_run = [
        agreement([v[r] for v in verdicts], human, cal.bootstrap_resamples, cal.bootstrap_seed)
        for r in range(runs)
    ]
    majority = [Counter(v).most_common(1)[0][0] for v in verdicts]
    rows = [
        {
            "id": i["id"],
            "human_faithful": h,
            "scores": scores[i["id"]],
            "faithful_votes": sum(v),
            "unstable": len(set(v)) > 1,
        }
        for i, h, v in zip(items, human, verdicts, strict=True)
    ]
    kappas = [a["kappa"] for a in per_run]
    return {
        "runs": runs,
        "per_run": per_run,
        "kappa_mean": mean(kappas),
        "kappa_min": min(kappas),
        "kappa_max": max(kappas),
        "unstable_items": sum(r["unstable"] for r in rows),
        "majority": agreement(majority, human, cal.bootstrap_resamples, cal.bootstrap_seed),
        "items": rows,
    }


def render(report: dict) -> str:
    s = report["summary"]
    pct = lambda x: f"{100 * x:.1f}%"  # noqa: E731
    lines = [
        f"# Judge variance on the calibration set — {report['date']}",
        "",
        f"- git `{report['git_sha']}`, config hash `{report['config_hash']}`",
        f"- judge setup `{report['judge_cache_id']}`, faithful threshold {report['threshold']}",
        f"- {s['per_run'][0]['n']} validated calibration items, {s['runs']} verdicts per item "
        f"(1 cached from the main report, {s['runs'] - 1} fresh); {report['new_calls']} new calls",
        "",
        "## Agreement per run",
        "",
        "| Run | Accuracy | Kappa | Kappa 95% interval | Not-faithful labels flagged |",
        "|---|---|---|---|---|",
    ]
    for r, a in enumerate(s["per_run"]):
        lo, hi = a["kappa_ci95"]
        lines.append(
            f"| {r} | {pct(a['accuracy'])} | {a['kappa']:.3f} | {lo:.3f} to {hi:.3f} "
            f"| {pct(a['detected'])} of {a['unfaithful']} |"
        )
    m = s["majority"]
    lo, hi = m["kappa_ci95"]
    lines += [
        "",
        f"- kappa across runs: mean {s['kappa_mean']:.3f}, min {s['kappa_min']:.3f}, "
        f"max {s['kappa_max']:.3f}",
        f"- items whose verdict changes between runs: {s['unstable_items']} of {m['n']}",
        f"- majority vote of the {s['runs']} verdicts: accuracy {pct(m['accuracy'])}, kappa "
        f"{m['kappa']:.3f} ({lo:.3f} to {hi:.3f}), flags {pct(m['detected'])} of the "
        f"{m['unfaithful']} not-faithful labels",
        "",
        "## Unstable or disagreeing items",
        "",
        "| Item | Human | Scores per run | Faithful votes |",
        "|---|---|---|---|",
    ]
    for row in s["items"]:
        disagrees = (row["faithful_votes"] * 2 > s["runs"]) != row["human_faithful"]
        if row["unstable"] or disagrees:
            scores = ", ".join(f"{x:.3f}" for x in row["scores"])
            label = "faithful" if row["human_faithful"] else "not faithful"
            lines.append(
                f"| {row['id']} | {label} | {scores} | {row['faithful_votes']}/{s['runs']} |"
            )
    return "\n".join(lines)


def main() -> int:
    from eval.ragas_metrics import RagasJudge

    cfg, ecfg = load_config(), load_eval_config()
    sha, dirty = git_state()
    if dirty:
        print("uncommitted changes: commit before measuring", file=sys.stderr)
        return 1
    items = [c for c in load_calibration() if c["status"] == "validated"]
    # Faithfulness only: answer relevancy, the one user of the embedder, is never called.
    judge = RagasJudge(cfg, ecfg.judge, embedder=None)
    cache = JudgeCache(CACHE_DIR)
    scores, new_calls = repeated_scores(
        judge, cache, items, JudgeContext.load(cfg), ecfg.calibration.variance_repeats
    )
    threshold = ecfg.judge.faithful_threshold
    report = {
        "date": dt.date.today().isoformat(),
        "git_sha": sha,
        "config_hash": config_hash(cfg),
        "judge_cache_id": judge.cache_id,
        "threshold": threshold,
        "new_calls": new_calls,
        "summary": summarize(items, scores, threshold, ecfg),
    }
    stamp = f"{report['date']}_{sha}_{report['config_hash']}_judge-variance"
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / f"{stamp}.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n"
    )
    (REPORTS / f"{stamp}.md").write_text(render(report) + "\n", "utf-8", newline="\n")
    print(f"report: {REPORTS / stamp}.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
