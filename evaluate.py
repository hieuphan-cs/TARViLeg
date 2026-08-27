"""
Standalone Evaluation and Benchmarking Script for TARViLeg.
"""

import argparse
from pathlib import Path
from src.core.config import settings
from src.core.logger import logger
from src.evaluation.evaluator import LegalEvaluator
from src.retrieval.pipeline import RetrievalPipeline
from rich.console import Console
from rich.table import Table

console = Console()


def run_eval(benchmark_file: str, data_file: str, k: int = 5):
    pipeline = RetrievalPipeline(config=settings)
    pipeline.initialize_from_data(data_path=data_file, force_rebuild=False)

    evaluator = LegalEvaluator(retriever=pipeline.retriever)
    queries = evaluator.load_benchmark_dataset(benchmark_file)

    console.print(f"\n[bold green]Bắt đầu đánh giá khoa học trên {len(queries)} câu hỏi mẫu (k={k})...[/bold green]")
    report = evaluator.evaluate_queries(eval_queries=queries, k=k)

    table = Table(title="BÁO CÁO KẾT QUẢ BENCHMARK (TARViLeg)", show_header=True, header_style="bold cyan")
    table.add_column("Chỉ Số (Metric)", style="bold white", width=30)
    table.add_column("Điểm Số", style="bold yellow", justify="right", width=18)

    table.add_row("Mean Reciprocal Rank (MRR@5)", f"{report.mrr_at_5:.4f}")
    table.add_row("NDCG@5", f"{report.ndcg_at_5:.4f}")
    table.add_row("Recall@5", f"{report.recall_at_5:.4f}")
    table.add_row("Precision@5", f"{report.precision_at_5:.4f}")
    table.add_row("Hit Rate@5", f"{report.hit_rate_at_5 * 100:.1f}%")
    table.add_row("Độ chính xác Hiệu lực Thời gian (Validity Acc)", f"{report.mean_temporal_validity_acc * 100:.1f}%")
    table.add_row("Độ trễ trung bình mỗi câu", f"{report.avg_retrieval_latency_ms:.2f} ms")

    console.print(table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TARViLeg Benchmark Evaluation")
    parser.add_argument("--benchmark", "-b", type=str, default="data/sample/benchmark_queries.json")
    parser.add_argument("--data", "-d", type=str, default="data/sample/sample_law.json")
    parser.add_argument("--top_k", "-k", type=int, default=5)
    args = parser.parse_args()

    run_eval(benchmark_file=args.benchmark, data_file=args.data, k=args.top_k)
