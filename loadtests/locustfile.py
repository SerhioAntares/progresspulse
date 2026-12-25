import time
from itertools import cycle

from locust import HttpUser, between, task

USERNAMES = cycle([f"loadtest{i}" for i in range(20)])
PASSWORD = "loadtestpass123"


class ProgressPulseUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.username = next(USERNAMES)
        r = self.client.post(
            "/api/token/",
            json={"username": self.username, "password": PASSWORD},
        )
        if r.status_code != 200:
            raise Exception(f"Login failed: {r.status_code} {r.text}")
        data = r.json()
        self.access = data["access"]
        self.refresh = data["refresh"]
        self.headers = {"Authorization": f"Bearer {self.access}"}
        self.last_refresh = time.time()

    def _refresh_if_needed(self):
        if time.time() - self.last_refresh > 600:  # 10 минут
            r = self.client.post("/api/token/refresh/", json={"refresh": self.refresh})
            if r.status_code == 200:
                self.access = r.json()["access"]
                self.headers = {"Authorization": f"Bearer {self.access}"}
                self.last_refresh = time.time()

    @task(3)
    def today(self):
        self._refresh_if_needed()
        self.client.get("/api/today/", headers=self.headers)

    @task(2)
    def plans(self):
        self._refresh_if_needed()
        self.client.get("/api/plans/", headers=self.headers)

    @task(1)
    def calendar(self):
        self._refresh_if_needed()
        self.client.get("/api/activity-calendar/", headers=self.headers)
