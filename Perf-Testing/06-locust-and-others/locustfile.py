"""check: syntax   (needs Locust and the practice server)

locust -f locustfile.py --headless -u 50 -r 25 -t 20s --host http://localhost:8000
"""
from locust import HttpUser, LoadTestShape, between, events, task


class Shopper(HttpUser):
    wait_time = between(0.5, 1.5)                    # think time between tasks

    def on_start(self):                              # once per user
        reply = self.client.post("/login", json={"user": "u1"})
        self.client.headers["Authorization"] = f"Bearer {reply.json()['token']}"

    @task(5)                                         # 5 of 6 actions are browsing
    def browse(self):
        self.client.get("/products")

    @task(1)
    def order(self):
        with self.client.post("/orders", json={"sku": "BOOK-1"}, catch_response=True) as reply:
            if reply.status_code != 201:
                reply.failure(f"order refused: {reply.status_code}")
            elif reply.elapsed.total_seconds() > 1:
                reply.failure("order took over a second")


@events.quitting.add_listener
def pass_or_fail(environment, **_):                  # makes the CI job fail when the target is missed
    total = environment.stats.total
    if total.fail_ratio > 0.01 or (total.get_response_time_percentile(0.95) or 0) > 300:
        environment.process_exit_code = 1


class Steps(LoadTestShape):
    """Add 20 users every 5 seconds. Locust uses a shape when it finds one, so it must be switched off if not wanted."""
    abstract = True

    def tick(self):
        step = int(self.get_run_time() // 5) + 1
        return (step * 20, 20) if step <= 4 else None
