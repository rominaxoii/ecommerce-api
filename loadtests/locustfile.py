import random
import uuid

from locust import HttpUser, between, task


class Browser(HttpUser):
    """Anonymous visitor who looks at products and vendors."""

    weight = 9
    wait_time = between(1, 3)

    def on_start(self):
        self.cursor = None
        self.product_ids = []
        self.vendor_ids = []
        response = self.client.get(
            "/v1/products", params={"page_size": 100}, name="/v1/products (setup)"
        )
        if response.ok:
            products = response.json()["items"]
            self.product_ids = [p["id"] for p in products]
            self.vendor_ids = list({p["vendor"]["id"] for p in products})

    @task(5)
    def list_products(self):
        # Scroll forward through the list; sometimes go back to the start.
        if random.random() < 0.1:
            self.cursor = None
        params = {"page_size": 20}
        if self.cursor:
            params["cursor"] = self.cursor
        response = self.client.get("/v1/products", params=params, name="/v1/products")
        if response.ok:
            self.cursor = response.json()["next_cursor"]

    @task(3)
    def view_product(self):
        if not self.product_ids:
            return
        product_id = random.choice(self.product_ids)
        self.client.get(
            f"/v1/products/{product_id}", name="/v1/products/{product_id}"
        )

    @task(2)
    def view_vendor_products(self):
        if not self.vendor_ids:
            return
        vendor_id = random.choice(self.vendor_ids)
        self.client.get(
            f"/v1/vendors/{vendor_id}/products",
            name="/v1/vendors/{vendor_id}/products",
        )


class Seller(HttpUser):
    """Registered user who owns a vendor and adds products."""

    weight = 1
    wait_time = between(2, 5)

    def on_start(self):
        self.headers = {}
        self.vendor_id = None

        suffix = uuid.uuid4().hex[:12]
        username = f"load_{suffix}"
        password = "password123"
        phone = "09" + str(uuid.uuid4().int % 10**9).zfill(9)

        self.client.post(
            "/v1/users",
            json={
                "first_name": "Load",
                "last_name": "Test",
                "username": username,
                "phone": phone,
                "password": password,
            },
            name="/v1/users (register)",
        )
        response = self.client.post(
            "/v1/auth/login",
            data={"username": username, "password": password},
            name="/v1/auth/login",
        )
        if not response.ok:
            return
        self.headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

        response = self.client.post(
            "/v1/vendors",
            json={"name": f"Load Vendor {suffix}"},
            headers=self.headers,
            name="/v1/vendors (create)",
        )
        if response.ok:
            self.vendor_id = response.json()["id"]

    @task(3)
    def add_product(self):
        if self.vendor_id is None:
            return
        self.client.post(
            f"/v1/vendors/{self.vendor_id}/products",
            json={
                "name": f"Load product {uuid.uuid4().hex[:8]}",
                "price": random.randint(10_000, 1_000_000),
                "stock": 10,
            },
            headers=self.headers,
            name="/v1/vendors/{vendor_id}/products (create)",
        )

    @task(1)
    def who_am_i(self):
        if not self.headers:
            return
        self.client.get("/v1/users/me", headers=self.headers, name="/v1/users/me")


class StatsViewer(HttpUser):
    """Logged-in user who keeps opening the platform dashboard."""

    weight = 1
    wait_time = between(1, 3)

    def on_start(self):
        self.headers = {}
        suffix = uuid.uuid4().hex[:12]
        username = f"stats_{suffix}"
        password = "password123"
        phone = "09" + str(uuid.uuid4().int % 10**9).zfill(9)

        self.client.post(
            "/v1/users",
            json={
                "first_name": "Stats",
                "last_name": "Viewer",
                "username": username,
                "phone": phone,
                "password": password,
            },
            name="/v1/users (register)",
        )
        response = self.client.post(
            "/v1/auth/login",
            data={"username": username, "password": password},
            name="/v1/auth/login",
        )
        if response.ok:
            self.headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    @task
    def platform_stats(self):
        if not self.headers:
            return
        self.client.get("/v1/stats/platform", headers=self.headers, name="/v1/stats/platform")


VENDOR_OWNER = {"username": "load_vendor_owner", "password": "password123"}
BUSY_VENDOR_ID = 3


class VendorStatsViewer(HttpUser):
    """Owner of a busy vendor who keeps opening the vendor dashboard."""

    weight = 1
    wait_time = between(1, 3)

    def on_start(self):
        self.headers = {}
        response = self.client.post("/v1/auth/login", data=VENDOR_OWNER, name="/v1/auth/login")
        if response.ok:
            self.headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    @task
    def vendor_stats(self):
        if not self.headers:
            return
        self.client.get(
            f"/v1/vendors/{BUSY_VENDOR_ID}/stats",
            headers=self.headers,
            name="/v1/vendors/{vendor_id}/stats",
        )