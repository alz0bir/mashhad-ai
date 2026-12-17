"""Minimal worker bootstrap.

Durable task handlers, retries, idempotency and dead-letter handling are
introduced with the job-processing milestone. No customer data is mutated yet.
"""
import os
import time


def main() -> None:
    interval = max(1, int(os.getenv("WORKER_POLL_SECONDS", "5")))
    print("Mashhad worker started; no task handlers registered yet.", flush=True)
    while True:
        time.sleep(interval)


if __name__ == "__main__":
    main()
