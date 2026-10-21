"""
Main CLI Application for TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.core.config import AppSettings, settings
from src.core.exceptions import AuthenticationError, TARViLegException
from src.core.logger import logger
from src.evaluation.evaluator import LegalEvaluator
from src.generation.gemma_generator import GemmaLegalGenerator
from src.retrieval.pipeline import RetrievalPipeline
from src.schemas.query import UserQuery
from src.schemas.response import RetrievedDocument

console = Console()


def print_banner():
    banner_text = """[bold cyan]
  _______       _____  __      ___ _                 
 |__   __|/\\   |  __ \\ \\ \\    / (_) |                
    | |  /  \\  | |__) | \\ \\  / / _| |     ___  __ _  
    | | / /\\ \\ |  _  /   \\ \\/ / | | |    / _ \\/ _` | 
    | |/ ____ \\| | \\ \\    \\  /  | | |___|  __/ (_| | 
    |_/_/    \\_\\_|  \\_\\    \\/   |_|______\\___|\\__, | 
                                               __/ | 
                                              |___/  
[/bold cyan]
[bold green]Time-Aware Retrieval for Vietnamese Legal Documents (TARViLeg v1.0.0)[/bold green]
[dim]Hệ thống Truy Xuất & Hỏi Đáp Pháp Luật Việt Nam Nhận Biết Thời Gian & Hiệu Lực[/dim]
"""
    console.print(banner_text)


def display_retrieval_results(query: str, retrieved_docs: list[RetrievedDocument]):
    if not retrieved_docs:
        console.print("[bold yellow]Không tìm thấy tài liệu phù hợp.[/bold yellow]")
        return

    table = Table(title=f"Kết Quả Truy Xuất (Query: '{query}')", show_header=True, header_style="bold magenta")
    table.add_column("#", style="dim", width=4)
    table.add_column("Văn Bản / Số Hiệu", style="cyan", width=30)
    table.add_column("Điều / Khoản", style="yellow", width=18)
    table.add_column("Hiệu Lực", style="green", width=14)
    table.add_column("Trạng Thái", style="magenta", width=16)
    table.add_column("BM25", justify="right", width=8)
    table.add_column("Time Score", justify="right", width=10)
    table.add_column("Final Score", justify="right", style="bold red", width=11)

    for i, doc in enumerate(retrieved_docs, start=1):
        meta = doc.metadata
        title = meta.document_title or "Không rõ"
        if meta.doc_identity:
            title += f"\n({meta.doc_identity})"

        art = f"Điều {meta.article_number}" if meta.article_number is not None else "N/A"
        if meta.clause_number is not None:
            art += f", Khoản {meta.clause_number}"

        eff_date = meta.effect_date or "N/A"
        status = meta.effect_status_name or "N/A"

        table.add_row(
            str(i),
            title,
            art,
            eff_date,
            status,
            f"{doc.bm25_score:.2f}",
            f"{doc.temporal_score:.2f}",
            f"{doc.score:.4f}"
        )

    console.print(table)


def run_single_query(
    query_text: str,
    pipeline: RetrievalPipeline,
    generator: Optional[GemmaLegalGenerator],
    top_k: int = 5,
    generate_answer: bool = True
):
    console.print(f"\n[bold green]Truy vấn:[/bold green] [bold white]{query_text}[/bold white]")
    
    # 1. Retrieval
    retrieval_result = pipeline.retriever.retrieve(query=query_text, top_k=top_k)
    display_retrieval_results(query_text, retrieval_result.documents)

    # 2. Generation
    if generate_answer and generator:
        console.print("\n[bold cyan]Đang sinh câu trả lời từ LLM...[/bold cyan]")
        try:
            answer_res = generator.generate(query=query_text, retrieved_docs=retrieval_result.documents)
            
            console.print(Panel(
                answer_res.answer,
                title=f"[bold green]Câu Trả Lời ({answer_res.model_name})[/bold green]",
                border_style="green",
                padding=(1, 2)
            ))
            
            console.print(f"[dim]Thời gian truy xuất: {retrieval_result.retrieval_time_ms:.1f}ms | Thời gian sinh: {answer_res.generation_time_ms:.1f}ms[/dim]\n")
        except AuthenticationError as auth_err:
            console.print(f"[bold red]Cảnh báo bảo mật/API:[/bold red] {auth_err}")
            console.print("[yellow]Vui lòng cung cấp GOOGLE_API_KEY trong file .env để sử dụng tính năng sinh câu trả lời.[/yellow]\n")
        except Exception as gen_err:
            console.print(f"[bold red]Lỗi khi sinh câu trả lời:[/bold red] {gen_err}\n")


def interactive_loop(pipeline: RetrievalPipeline, generator: Optional[GemmaLegalGenerator], top_k: int = 5):
    console.print("\n[bold yellow]Bắt đầu phiên hỏi đáp tương tác (Gõ 'exit' hoặc 'quit' để thoát).[/bold yellow]")
    while True:
        try:
            query = console.input("\n[bold cyan]Nhập câu hỏi tra cứu pháp luật:[/bold cyan] ").strip()
            if query.lower() in ("exit", "quit", "q"):
                console.print("[green]Đã thoát chương trình.[/green]")
                break
            if not query:
                continue

            run_single_query(
                query_text=query,
                pipeline=pipeline,
                generator=generator,
                top_k=top_k,
                generate_answer=True
            )
        except KeyboardInterrupt:
            console.print("\n[green]Đã thoát chương trình.[/green]")
            break


def run_benchmark(pipeline: RetrievalPipeline, benchmark_file: str, top_k: int = 5):
    console.print(f"\n[bold cyan]Khởi chạy đánh giá benchmark từ file: {benchmark_file}...[/bold cyan]")
    evaluator = LegalEvaluator(retriever=pipeline.retriever)
    queries = evaluator.load_benchmark_dataset(benchmark_file)
    report = evaluator.evaluate_queries(eval_queries=queries, k=top_k)

    table = Table(title="KẾT QUẢ ĐÁNH GIÁ BENCHMARK (IR & TEMPORAL METRICS)", show_header=True, header_style="bold green")
    table.add_column("Chỉ Số Đánh Giá (Metric)", style="cyan", width=35)
    table.add_column("Giá Trị Đạt Được", style="bold yellow", justify="right", width=20)

    table.add_row("Tổng số câu hỏi kiểm thử (Queries)", str(report.total_queries))
    table.add_row("Mean Reciprocal Rank (MRR@5)", f"{report.mrr_at_5:.4f}")
    table.add_row("NDCG@5", f"{report.ndcg_at_5:.4f}")
    table.add_row("Recall@5", f"{report.recall_at_5:.4f}")
    table.add_row("Precision@5", f"{report.precision_at_5:.4f}")
    table.add_row("Hit Rate@5", f"{report.hit_rate_at_5 * 100:.1f}%")
    table.add_row("Temporal Validity Accuracy@5", f"{report.mean_temporal_validity_acc * 100:.1f}%")
    table.add_row("Thời gian truy xuất trung bình (Latency)", f"{report.avg_retrieval_latency_ms:.2f} ms")

    console.print(table)


def main():
    print_banner()

    parser = argparse.ArgumentParser(description="TARViLeg CLI Application")
    parser.add_argument("--query", "-q", type=str, help="Chạy một câu truy vấn đơn lẻ")
    parser.add_argument("--data", "-d", type=str, default=None, help="Đường dẫn file dữ liệu luật JSON")
    parser.add_argument("--top_k", "-k", type=int, default=settings.retrieval.top_k, help="Số lượng tài liệu truy xuất")
    parser.add_argument("--rebuild", action="store_true", help="Bắt buộc build lại chỉ mục BM25")
    parser.add_argument("--benchmark", "-b", type=str, help="Đường dẫn file benchmark queries để đánh giá")
    parser.add_argument("--no_gen", action="store_true", help="Chỉ truy xuất, không gọi LLM sinh câu trả lời")
    parser.add_argument(
        "--method", "-m",
        type=str,
        default="pit_temporal",
        choices=["pit_temporal", "hybrid", "dense", "hard_filter", "sparse", "temporal"],
        help="Phương pháp retrieval: pit_temporal (mặc định), hybrid, dense, hard_filter, sparse, temporal"
    )

    args = parser.parse_args()

    # Initialize Pipeline
    data_path = args.data or settings.data.raw_data_path
    pipeline = RetrievalPipeline(config=settings)
    pipeline.initialize_from_data(
        data_path=data_path,
        force_rebuild=args.rebuild,
        retriever_type=args.method
    )

    # Initialize Generator
    generator = None if args.no_gen else GemmaLegalGenerator(config=settings)

    if args.benchmark:
        run_benchmark(pipeline=pipeline, benchmark_file=args.benchmark, top_k=args.top_k)
    elif args.query:
        run_single_query(
            query_text=args.query,
            pipeline=pipeline,
            generator=generator,
            top_k=args.top_k,
            generate_answer=not args.no_gen
        )
    else:
        interactive_loop(pipeline=pipeline, generator=generator, top_k=args.top_k)


if __name__ == "__main__":
    main()
