#!/usr/bin/env python3
import argparse
import statistics
import time
from pathlib import Path

from vgrep.daemon.client import EmbeddingDaemonClient
from vgrep.daemon.management import start_embedding_daemon
from vgrep.embedding.provider import SentenceTransformerEmbeddingProvider


def benchmark_cold_in_process_embedding(
    query: str,
    runs: int,
) -> list[float]:
    cold_latencies_milliseconds: list[float] = []
    for _ in range(runs):
        start_time = time.perf_counter()
        embedding_provider = SentenceTransformerEmbeddingProvider()
        embedding_provider.embed_texts([query])
        cold_latencies_milliseconds.append((time.perf_counter() - start_time) * 1000.0)
    return cold_latencies_milliseconds


def benchmark_warm_daemon_embedding(
    project_root: Path,
    query: str,
    runs: int,
) -> list[float]:
    start_embedding_daemon(project_root=project_root)
    daemon_client = EmbeddingDaemonClient(project_root=project_root)
    warm_latencies_milliseconds: list[float] = []
    for _ in range(runs):
        start_time = time.perf_counter()
        daemon_client.embed_texts([query])
        warm_latencies_milliseconds.append((time.perf_counter() - start_time) * 1000.0)
    return warm_latencies_milliseconds


def summarize_latencies(label: str, latencies_milliseconds: list[float]) -> str:
    percentile_95 = (
        statistics.quantiles(latencies_milliseconds, n=20)[18]
        if len(latencies_milliseconds) > 1
        else latencies_milliseconds[0]
    )
    return (
        f"{label}: runs={len(latencies_milliseconds)} "
        f"min={min(latencies_milliseconds):.2f}ms "
        f"avg={statistics.mean(latencies_milliseconds):.2f}ms "
        f"p95={percentile_95:.2f}ms "
        f"max={max(latencies_milliseconds):.2f}ms"
    )


def main() -> None:
    argument_parser = argparse.ArgumentParser(
        description="Benchmark vgrep cold-start vs warm-daemon embedding latency.",
    )
    argument_parser.add_argument(
        "--project-root",
        default=".",
        help="Project root where daemon state files are stored.",
    )
    argument_parser.add_argument(
        "--query",
        default="semantic search over local code",
        help="Embedding query string used for benchmark runs.",
    )
    argument_parser.add_argument(
        "--runs",
        type=int,
        default=10,
        help="Number of benchmark runs per mode.",
    )
    parsed_arguments = argument_parser.parse_args()

    project_root = Path(parsed_arguments.project_root).resolve()
    cold_latencies = benchmark_cold_in_process_embedding(
        query=parsed_arguments.query,
        runs=parsed_arguments.runs,
    )
    warm_latencies = benchmark_warm_daemon_embedding(
        project_root=project_root,
        query=parsed_arguments.query,
        runs=parsed_arguments.runs,
    )

    print(summarize_latencies("cold_in_process", cold_latencies))
    print(summarize_latencies("warm_daemon", warm_latencies))


if __name__ == "__main__":
    main()
