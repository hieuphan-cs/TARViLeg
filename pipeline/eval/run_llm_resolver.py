import argparse
import json
import os
import sys
import time
from pathlib import Path
from tqdm import tqdm

try:
    from pipeline.eval.metrics import evaluate_temporal_resolver
    from pipeline.eval.temporal_resolver import LLMTemporalResolver
    from pipeline.utils import resolve_gemini_api_key
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.eval.metrics import evaluate_temporal_resolver
    from pipeline.eval.temporal_resolver import LLMTemporalResolver
    from pipeline.utils import resolve_gemini_api_key


def main():
    parser = argparse.ArgumentParser(
        description="Run independent test-time LLMTemporalResolver strictly on (query, published_at)."
    )
    parser.add_argument("--bench", type=Path, default=Path("data/TARViLeg_benchmark.json"))
    parser.add_argument("--bundle-bench", type=Path, default=Path("data/colab_bundle/TARViLeg_benchmark.json"))
    parser.add_argument("--cache", type=Path, default=Path("data/llm_temporal_predictions.json"))
    parser.add_argument("--model", type=str, default=os.environ.get("TARVILEG_RESOLVER_MODEL", "gemini-3.1-flash-lite"))
    parser.add_argument("--rpm", type=float, default=15.0)
    parser.add_argument("--limit", type=int, default=int(os.environ.get("TARVILEG_LIMIT", "0")))
    parser.add_argument("--apply", action="store_true", help="Write predicted_target_time back to benchmark JSON files.")
    args = parser.parse_args()

    root_dir = Path(os.getcwd())
    api_key = resolve_gemini_api_key(root_dir)
    resolver = LLMTemporalResolver(
        api_key=api_key,
        model_name=args.model,
        cache_path=args.cache,
    )

    with open(args.bench, "r", encoding="utf-8") as f:
        bench_data = json.load(f)

    items = bench_data[: args.limit] if args.limit and args.limit > 0 else bench_data
    min_interval = (60.0 / max(args.rpm, 1.0)) + 0.3

    updated = []
    for sample in tqdm(items, desc="Resolving test-time target dates (LLM)"):
        qid = str(sample["id"])
        q_text = sample["query"]
        pub_at = sample.get("published_at")
        was_cached = qid in resolver.cache

        t0 = time.time()
        res = resolver.resolve(q_text, pub_at, cache_key=qid)
        rec = dict(sample)
        rec["predicted_target_time"] = res["predicted_target_time"]
        rec["predicted_target_time_type"] = res["predicted_target_time_type"]
        rec["temporal_resolver"] = res.get("resolver", "llm_independent_v1")
        updated.append(rec)

        if not was_cached:
            elapsed = time.time() - t0
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)

    eval_summary = evaluate_temporal_resolver(updated)
    print("\nIndependent LLM Temporal Resolver Evaluation:")
    print(json.dumps(eval_summary, ensure_ascii=False, indent=2))

    if args.apply:
        if len(updated) != len(bench_data):
            by_id = {str(r["id"]): r for r in updated}
            merged = [by_id.get(str(s["id"]), s) for s in bench_data]
        else:
            merged = updated
        for target_p in (args.bench, args.bundle_bench):
            if target_p.parent.exists():
                tmp = target_p.with_suffix(".json.tmp")
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(merged, f, ensure_ascii=False, indent=2)
                tmp.replace(target_p)
                print(f"Applied LLM predictions -> {target_p}")


if __name__ == "__main__":
    main()
