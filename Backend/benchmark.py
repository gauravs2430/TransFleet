"""
Async concurrency & latency benchmark for TransitOps FastAPI endpoints.
Runs against a live local Uvicorn server backed by MongoDB.
"""
import asyncio
import statistics
import time
import httpx

BASE_URL = "http://127.0.0.1:8000"
TOTAL_REQUESTS = 500
CONCURRENCY = 50


async def worker(client: httpx.AsyncClient, queue: asyncio.Queue, latencies: list[float], errors: list[int]):
    while not queue.empty():
        endpoint = queue.get_nowait()
        start = time.perf_counter()
        try:
            resp = await client.get(endpoint)
            if resp.status_code >= 400:
                errors.append(resp.status_code)
        except Exception:
            errors.append(-1)
        finally:
            latencies.append((time.perf_counter() - start) * 1000)
            queue.task_done()


async def run_benchmark(endpoint: str):
    queue: asyncio.Queue[str] = asyncio.Queue()
    for _ in range(TOTAL_REQUESTS):
        queue.put_nowait(endpoint)

    latencies: list[float] = []
    errors: list[int] = []

    limits = httpx.Limits(max_connections=CONCURRENCY, max_keepalive_connections=CONCURRENCY)
    async with httpx.AsyncClient(base_url=BASE_URL, limits=limits, timeout=10.0) as client:
        # Warm-up
        await client.get(endpoint)

        t0 = time.perf_counter()
        tasks = [asyncio.create_task(worker(client, queue, latencies, errors)) for _ in range(CONCURRENCY)]
        await asyncio.gather(*tasks)
        elapsed = time.perf_counter() - t0

    latencies.sort()
    p50 = statistics.median(latencies)
    p95 = latencies[int(0.95 * len(latencies)) - 1]
    p99 = latencies[int(0.99 * len(latencies)) - 1]
    rps = TOTAL_REQUESTS / elapsed

    print(f"\nEndpoint: {endpoint} | Requests: {TOTAL_REQUESTS} | Concurrency: {CONCURRENCY}")
    print(f"  Throughput : {rps:.1f} req/s")
    print(f"  P50 Latency: {p50:.2f} ms")
    print(f"  P95 Latency: {p95:.2f} ms")
    print(f"  P99 Latency: {p99:.2f} ms")
    print(f"  Errors     : {len(errors)}")


async def main():
    await run_benchmark("/api/dashboard/")
    await run_benchmark("/api/trips/")


if __name__ == "__main__":
    asyncio.run(main())
