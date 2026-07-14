"""
CONCEPT: Full CRUD Operations
API:     JSONPlaceholder - https://jsonplaceholder.typicode.com
         Free fake REST API — no auth, no sign-up required.

Tests:
  - POST   /posts  → create a new post (expects 201)
  - GET    /posts/1 → read a specific post (expects 200)
  - PUT    /posts/1 → full update/replace (expects 200)
  - PATCH  /posts/1 → partial update (expects 200)
  - DELETE /posts/1 → delete (expects 200)

Note: JSONPlaceholder is read-only under the hood — POST/PUT/PATCH/DELETE
calls are accepted and return realistic responses but nothing is actually
persisted.  This is ideal for learning and CI pipelines.
"""

from playwright.sync_api import sync_playwright
from faker import Faker

BASE_URL = "https://jsonplaceholder.typicode.com"
fake = Faker()


def test_create_post(playwright: sync_playwright):
    """POST /posts — create a new post and verify 201 + returned fields."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    payload = {
        "title": fake.sentence(nb_words=5),
        "body": fake.paragraph(),
        "userId": 1
    }

    response = context.post("/posts", data=payload,
                            headers={"Content-Type": "application/json"})

    print(f"Status : {response.status}")
    print(f"Body   : {response.json()}")

    assert response.status == 201, f"Expected 201, got {response.status}"

    body = response.json()
    assert "id" in body,         "Response should include an 'id'"
    assert body["title"] == payload["title"]
    assert body["userId"] == payload["userId"]


def test_read_post(playwright: sync_playwright):
    """GET /posts/1 — fetch an existing post and verify its structure."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/posts/1")

    print(f"Status : {response.status}")
    print(f"Body   : {response.json()}")

    assert response.status == 200

    body = response.json()
    for field in ("id", "title", "body", "userId"):
        assert field in body, f"Missing expected field: '{field}'"
    assert body["id"] == 1


def test_full_update_post(playwright: sync_playwright):
    """PUT /posts/1 — replace the entire resource."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    payload = {
        "id": 1,
        "title": fake.sentence(nb_words=4),
        "body": fake.paragraph(),
        "userId": 1
    }

    response = context.put("/posts/1", data=payload,
                           headers={"Content-Type": "application/json"})

    print(f"Status : {response.status}")
    print(f"Body   : {response.json()}")

    assert response.status == 200
    assert response.json()["title"] == payload["title"]


def test_partial_update_post(playwright: sync_playwright):
    """PATCH /posts/1 — update only the title, leave other fields untouched."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    new_title = fake.sentence(nb_words=3)
    response = context.patch("/posts/1",
                             data={"title": new_title},
                             headers={"Content-Type": "application/json"})

    print(f"Status    : {response.status}")
    print(f"New title : {response.json().get('title')}")

    assert response.status == 200
    assert response.json()["title"] == new_title


def test_delete_post(playwright: sync_playwright):
    """DELETE /posts/1 — delete a resource and confirm 200."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.delete("/posts/1")

    print(f"Status : {response.status}")
    print(f"Body   : {response.text()}")

    assert response.status == 200
