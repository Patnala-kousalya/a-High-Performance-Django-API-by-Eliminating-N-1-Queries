import sys
import time
import json
import os
import requests
from typing import Dict, Any


def benchmark_endpoint(url: str, num_requests: int = 50) -> Dict[str, Any]:
    print(f"Benchmarking {url} with {num_requests} requests...")
    query_counts = []
    response_times = []

    # Warm up request
    try:
        requests.get(url)
    except Exception as e:
        print(f"Error connecting to {url}: {e}")
        sys.exit(1)

    for i in range(num_requests):
        start_time = time.perf_counter()
        response = requests.get(url)
        end_time = time.perf_counter()

        if response.status_code != 200:
            print(f"Error: Request {i+1} returned status code {response.status_code}")
            sys.exit(1)

        query_count_header = response.headers.get("X-Query-Count")
        if query_count_header is None:
            print("Error: X-Query-Count header is missing. Ensure DEBUG=True in Django.")
            sys.exit(1)

        query_counts.append(int(query_count_header))
        response_times.append((end_time - start_time) * 1000.0)

    avg_query_count = sum(query_counts) // len(query_counts)
    avg_time = sum(response_times) / len(response_times)
    min_time = min(response_times)
    max_time = max(response_times)

    print(f"Results:")
    print(f"  Query Count: {avg_query_count}")
    print(f"  Average Response Time: {avg_time:.2f} ms")
    print(f"  Minimum Response Time: {min_time:.2f} ms")
    print(f"  Maximum Response Time: {max_time:.2f} ms\n")

    return {
        "query_count": avg_query_count,
        "avg_response_ms": round(avg_time, 2),
        "min_response_ms": round(min_time, 2),
        "max_response_ms": round(max_time, 2)
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python benchmark.py <url>                (e.g., http://localhost:8000/api/posts/naive)")
        print("  python benchmark.py all [base_url]       (e.g., python benchmark.py all http://localhost:8000)")
        sys.exit(1)

    arg = sys.argv[1]

    if arg == "all":
        base_url = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8000"
        base_url = base_url.rstrip('/')
        endpoints = {
            "naive": f"{base_url}/api/posts/naive",
            "optimized": f"{base_url}/api/posts/optimized",
            "advanced": f"{base_url}/api/posts/advanced"
        }
        results = {}
        for key, url in endpoints.items():
            results[key] = benchmark_endpoint(url)

        with open("submission.json", "w") as f:
            json.dump(results, f, indent=2)
        print("Saved benchmark results to submission.json")

    else:
        url = arg
        if "naive" in url:
            key = "naive"
        elif "optimized" in url:
            key = "optimized"
        elif "advanced" in url:
            key = "advanced"
        else:
            print("Error: Could not identify endpoint type from URL. URL must contain 'naive', 'optimized', or 'advanced'.")
            sys.exit(1)

        stats = benchmark_endpoint(url)

        # Load existing submission.json if it exists
        results = {}
        if os.path.exists("submission.json"):
            try:
                with open("submission.json", "r") as f:
                    results = json.load(f)
            except Exception:
                pass

        results[key] = stats

        with open("submission.json", "w") as f:
            json.dump(results, f, indent=2)
        print(f"Updated '{key}' key in submission.json")


if __name__ == "__main__":
    main()
