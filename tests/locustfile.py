import random
from uuid import uuid4

from locust import HttpUser, task, between


def sample_fields():
    return {
        "name": f"Product-{uuid4().hex[:8]}",
        "price": round(random.uniform(10, 500), 2),
        "description": "Load test product",
        "stock": random.randint(0, 100),
    }


class ProductUser(HttpUser):
    wait_time = between(0.2, 0.8)

    def on_start(self):
        # Create a product to work with
        payload = {"fields": sample_fields()}
        r = self.client.post("/", json=payload, name="POST /")
        if r.status_code == 201:
            self.product_id = r.json()["data"]["_id"]
        else:
            self.product_id = None

    @task(3)
    def list_products(self):
        self.client.get("/?page=1&size=10", name="GET /")

    @task(2)
    def get_product(self):
        if self.product_id:
            self.client.get(f"/{self.product_id}", name="GET /{id}")

    @task(2)
    def update_product(self):
        if not self.product_id:
            return
        payload = {
            "id": self.product_id,
            "fields": {"price": round(random.uniform(10, 500), 2)},
        }
        self.client.patch("/", json=payload, name="PATCH /")

    @task(1)
    def create_product(self):
        payload = {"fields": sample_fields()}
        self.client.post("/", json=payload, name="POST /")

    @task(1)
    def delete_product(self):
        if self.product_id:
            r = self.client.delete(f"/?id={self.product_id}", name="DELETE /")
            payload = {"fields": sample_fields()}
            r2 = self.client.post("/", json=payload, name="POST /")
            if r2.status_code == 201:
                self.product_id = r2.json()["data"]["_id"]
            else:
                self.product_id = None
