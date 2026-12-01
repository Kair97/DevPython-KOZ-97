import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

TIMEOUT = 10.0
MAX_WORKERS = 10
MAX_CONCURRENT = 10


def load_urls(file_path: Path) -> list[str]:
    urls = []
    with open(file_path, encoding="utf-8") as f:
        for line in f:
            url = line.strip()
            if url:
                urls.append(url)
    return urls


def fetch(client: httpx.Client, url: str) -> bool:
    try:
        response = client.get(url)
        return response.is_success
    except httpx.HTTPError as error:
        print(f"  error: {url} -> {type(error).__name__}")
        return False


def run_sequential(urls: list[str]) -> list[bool]:
    results = []
    with httpx.Client(timeout=TIMEOUT, follow_redirects=True) as client:
        for url in urls:
            results.append(fetch(client, url))
    return results


def run_threads(urls: list[str]) -> list[bool]:
    with httpx.Client(timeout=TIMEOUT, follow_redirects=True) as client:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            results = list(pool.map(lambda url: fetch(client, url), urls))
    return results


async def fetch_async(client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore) -> bool:
    async with semaphore:
        try:
            response = await client.get(url)
            return response.is_success
        except httpx.HTTPError as error:
            print(f"  error: {url} -> {type(error).__name__}")
            return False


async def run_async(urls: list[str]) -> list[bool]:
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
        tasks = [fetch_async(client, url, semaphore) for url in urls]
        results = await asyncio.gather(*tasks)
    return list(results)


def measure(name: str, func, urls: list[str]) -> None:
    start = time.perf_counter()
    results = func(urls)
    seconds = time.perf_counter() - start

    ok = results.count(True)
    failed = results.count(False)
    print(f"{name:<12} | {seconds:6.2f} s | ok: {ok:2} | failed: {failed:2}")


def main() -> None:
    urls = load_urls(Path(__file__).parent / "urls.txt")
    print(f"Loaded {len(urls)} URLs\n")

    measure("sequential", run_sequential, urls)
    measure("threads", run_threads, urls)
    measure("asyncio", lambda u: asyncio.run(run_async(u)), urls)


if __name__ == "__main__":
    main()
