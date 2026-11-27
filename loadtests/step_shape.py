from locust import LoadTestShape


class StepLoad(LoadTestShape):
    """Increase the number of users in steps and stop after 5 minutes."""

    stages = [
        {"duration": 60, "users": 10, "spawn_rate": 10},
        {"duration": 120, "users": 50, "spawn_rate": 10},
        {"duration": 180, "users": 100, "spawn_rate": 20},
        {"duration": 240, "users": 200, "spawn_rate": 40},
        {"duration": 300, "users": 400, "spawn_rate": 80},
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return stage["users"], stage["spawn_rate"]
        return None