import time
import statistics
import sys
import os

# Add the rpc_lib directory to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
rpc_lib_path = os.path.abspath(os.path.join(script_dir, "..", "rpc_lib", "python"))
sys.path.insert(0, rpc_lib_path)

from rpc_client_stub import RPCClient
from rpc_exceptions import ConnectionError


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def measure(invoke, check, seconds=0.5):
    """Call `invoke` for about `seconds` and summarize the per-call cost."""
    for _ in range(3):
        check(invoke())

    probe_start = time.perf_counter()
    check(invoke())
    one_call = time.perf_counter() - probe_start
    if one_call <= 0:
        batch = 200
    else:
        batch = max(1, min(200, int(0.02 / one_call)))

    samples_us = []
    calls = 0
    timed = 0.0
    deadline = time.perf_counter() + seconds
    while time.perf_counter() < deadline or len(samples_us) < 5:
        start = time.perf_counter()
        result = None
        for _ in range(batch):
            result = invoke()
        elapsed = time.perf_counter() - start
        check(result)
        samples_us.append((elapsed / batch) * 1_000_000)
        calls += batch
        timed += elapsed
        if calls >= 50000:
            break

    return {
        "calls": calls,
        "batch": batch,
        "median_us": statistics.median(samples_us),
        "calls_per_sec": calls / timed if timed else 0.0,
    }


def print_row(label, stats):
    print(
        "{:<25} {:>8} {:>8} {:>14.1f} {:>12.0f}".format(
            label,
            stats["calls"],
            stats["batch"],
            stats["median_us"],
            stats["calls_per_sec"],
        )
    )


def test_paper_inspired_performance(host, port):
    """Latency across the argument sizes used by the original benchmark."""
    print("\n=== Call Cost by Argument Size ===")
    print("Each case runs for about 0.5 seconds. The return value is checked.")

    cases = [
        ("no_return", [], "No args/results", lambda result: expect(result is None, "no_return")),
        ("is_positive", [5], "1 arg/result", lambda result: expect(result is True, "is_positive")),
        ("add", [5, 10], "2 args/1 result", lambda result: expect(result == 15, "add")),
        ("echo", ["x" * 4], "4-byte payload", lambda result: expect(result == "x" * 4, "echo 4")),
        ("echo", ["x" * 40], "40-byte payload", lambda result: expect(result == "x" * 40, "echo 40")),
        ("echo", ["x" * 100], "100-byte payload", lambda result: expect(result == "x" * 100, "echo 100")),
        ("echo", ["x" * 1000], "1000-byte payload", lambda result: expect(result == "x" * 1000, "echo 1000")),
        ("sum_array", [[1]], "1 word array", lambda result: expect(result == 1, "sum 1")),
        ("sum_array", [[1, 2, 3, 4]], "4 word array", lambda result: expect(result == 10, "sum 4")),
        ("sum_array", [list(range(10))], "10 word array", lambda result: expect(result == 45, "sum 10")),
        ("sum_array", [list(range(40))], "40 word array", lambda result: expect(result == 780, "sum 40")),
        ("sum_array", [list(range(100))], "100 word array", lambda result: expect(result == 4950, "sum 100")),
    ]

    print(
        "{:<25} {:>8} {:>8} {:>14} {:>12}".format(
            "Test Case", "Calls", "Batch", "Median (us)", "Calls/s"
        )
    )
    print("-" * 72)

    with RPCClient(host, port) as client:
        for function, args, label, check in cases:
            stats = measure(
                lambda function=function, args=args: client.call(function, *args),
                check,
            )
            print_row(label, stats)


def test_data_size_scaling(host, port):
    """Cost of echo as the string grows."""
    print("\n=== Payload Size ===")
    print("Each size runs for about 0.5 seconds. The echoed length is checked.")

    sizes = [10, 100, 1000, 10000, 100000, 1000000]
    print(
        "{:<25} {:>8} {:>8} {:>14} {:>12}".format(
            "Size (bytes)", "Calls", "Batch", "Median (us)", "Calls/s"
        )
    )
    print("-" * 72)

    with RPCClient(host, port) as client:
        for size in sizes:
            payload = "x" * size
            stats = measure(
                lambda payload=payload: client.call("echo", payload),
                lambda result, size=size: expect(
                    isinstance(result, str)
                    and len(result) == size
                    and result[:1] == "x"
                    and result[-1:] == "x",
                    f"echo mismatch for {size}",
                ),
            )
            print_row(str(size), stats)


def test_throughput(host, port):
    """Sustained call rate for a small call and a 1 KB call."""
    print("\n=== Throughput ===")
    print("Each run lasts about 1 second and counts only calls with the right result.")

    with RPCClient(host, port) as client:
        add_stats = measure(
            lambda: client.call("add", 7, 35),
            lambda result: expect(result == 42, "throughput add"),
            seconds=1.0,
        )
        echo_stats = measure(
            lambda: client.call("echo", "x" * 1000),
            lambda result: expect(result == "x" * 1000, "throughput echo"),
            seconds=1.0,
        )

    print(
        f"add:       {add_stats['calls_per_sec']:.0f} calls/s "
        f"over {add_stats['calls']} calls, median {add_stats['median_us']:.1f} us"
    )
    print(
        f"echo 1KB:  {echo_stats['calls_per_sec']:.0f} calls/s "
        f"over {echo_stats['calls']} calls, median {echo_stats['median_us']:.1f} us"
    )


def main():
    if len(sys.argv) != 3:
        print("Usage: python benchmark.py <host> <port>")
        sys.exit(1)

    host = sys.argv[1]
    try:
        port = int(sys.argv[2])
        if not (0 <= port <= 65535):
            raise ValueError("Port number must be between 0 and 65535")
    except ValueError:
        print("Invalid port number.")
        sys.exit(1)

    print("\nStarting RPC performance benchmark")

    try:
        test_paper_inspired_performance(host, port)
        test_data_size_scaling(host, port)
        test_throughput(host, port)
        print("\nAll benchmark cases completed.")
    except ConnectionError as exc:
        print(f"\nBenchmark failed: could not connect to server: {exc}")
        print(f"Make sure the server is running on {host}:{port}")
        sys.exit(1)
    except Exception as exc:
        print(f"\nBenchmark failed: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
