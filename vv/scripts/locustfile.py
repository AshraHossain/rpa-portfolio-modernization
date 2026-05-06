"""Performance test suite — VVP-001 PERF-001 through PERF-004.

Usage:
    locust -f locustfile.py --host http://localhost --headless \
           -u 50 -r 5 --run-time 60s

Results are compared against legacy baselines defined in VVP-001 Section 3.3.
"""
from locust import HttpUser, task, between, constant_throughput


class BotHealthUser(HttpUser):
    """PERF-004: 50 concurrent /health requests at steady state."""
    wait_time = constant_throughput(1)

    @task
    def health_bot001(self):
        with self.client.get("http://localhost:8001/health", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Health check failed: {resp.status_code}")
            elif resp.elapsed.total_seconds() > 0.2:
                resp.failure(f"Health check too slow: {resp.elapsed.total_seconds():.3f}s")

    @task
    def health_bot002(self):
        with self.client.get("http://localhost:8002/health", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Health check failed: {resp.status_code}")

    @task
    def health_bot004(self):
        with self.client.get("http://localhost:8004/health", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Health check failed: {resp.status_code}")

    @task
    def health_bot005(self):
        with self.client.get("http://localhost:8005/health", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Health check failed: {resp.status_code}")


class BotRunTriggerUser(HttpUser):
    """PERF-001/003: Trigger bot runs and measure end-to-end latency."""
    wait_time = between(5, 15)

    @task(3)
    def trigger_bot001(self):
        with self.client.post("http://localhost:8001/run", catch_response=True,
                              timeout=120) as resp:
            if resp.status_code not in (200, 202):
                resp.failure(f"Run trigger failed: {resp.status_code}")

    @task(1)
    def trigger_bot005(self):
        with self.client.post("http://localhost:8005/run", catch_response=True,
                              timeout=30) as resp:
            if resp.status_code not in (200, 202):
                resp.failure(f"Compliance run failed: {resp.status_code}")
