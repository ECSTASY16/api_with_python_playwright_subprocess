"""
CONCEPT: Pagination & Query Parameters
API:     DummyJSON - https://dummyjson.com
         Free REST API with real limit/skip pagination — no sign-up required.

DummyJSON pagination uses limit + skip (offset-based), not page numbers:
  GET /users?limit=3&skip=0   → first 3 users
  GET /users?limit=3&skip=3   → next 3 users (page 2 equivalent)

Response envelope:
  { "users": [...], "total": 208, "skip": 0, "limit": 3 }

Tests:
  - limit param controls how many items are returned
  - skip param offsets the result window (no overlap between pages)
  - total field is consistent across requests
  - skip beyond total returns an empty list
  - Single resource lookup via path param
  - Search / filter via query param (?search=John)
"""

from playwright.sync_api import sync_playwright
import math

BASE_URL = "https://dummyjson.com"


def test_limit_controls_page_size(playwright: sync_playwright):
    """GET /users?limit=3 should return exactly 3 users."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/users", params={"limit": 3, "skip": 0})

    assert response.status == 200
    body = response.json()
    print(f"limit={body['limit']}, skip={body['skip']}, total={body['total']}, "
          f"returned={len(body['users'])}")

    assert body["limit"] == 3
    assert len(body["users"]) == 3, \
        f"Expected 3 users, got {len(body['users'])}"
    print("✅ limit=3 returns exactly 3 users")


def test_skip_returns_next_page(playwright: sync_playwright):
    """skip=0 and skip=3 should return non-overlapping sets of users."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    page1 = context.get("/users", params={"limit": 3, "skip": 0}).json()
    page2 = context.get("/users", params={"limit": 3, "skip": 3}).json()

    ids_page1 = {u["id"] for u in page1["users"]}
    ids_page2 = {u["id"] for u in page2["users"]}

    print(f"IDs page 1: {ids_page1}")
    print(f"IDs page 2: {ids_page2}")

    assert ids_page1.isdisjoint(ids_page2), \
        "Page 1 and page 2 share user IDs — pagination is broken"
    print("✅ Pages return distinct, non-overlapping users")


def test_total_is_consistent_across_pages(playwright: sync_playwright):
    """total count must be the same regardless of which page is requested."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    resp1 = context.get("/users", params={"limit": 5, "skip": 0}).json()
    resp2 = context.get("/users", params={"limit": 5, "skip": 10}).json()

    print(f"Total from page 1: {resp1['total']}, from page 3: {resp2['total']}")

    assert resp1["total"] == resp2["total"], \
        f"total mismatch: {resp1['total']} vs {resp2['total']}"
    print(f"✅ total={resp1['total']} is consistent across pages")


def test_skip_beyond_total_returns_empty(playwright: sync_playwright):
    """Skipping past the last record should return an empty list."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    total = context.get("/users", params={"limit": 1}).json()["total"]
    response = context.get("/users", params={"limit": 10, "skip": total + 100})

    assert response.status == 200
    body = response.json()
    print(f"skip={total + 100}, users returned: {body['users']}")

    assert body["users"] == [], \
        f"Expected empty list when skip > total, got: {body['users']}"
    print("✅ Out-of-range skip returns empty list, not an error")


def test_single_resource_lookup(playwright: sync_playwright):
    """GET /users/1 — fetch a single user by ID."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/users/1")

    assert response.status == 200
    user = response.json()
    print(f"User: id={user['id']}, name={user['firstName']} {user['lastName']}")

    assert user["id"] == 1
    assert "firstName" in user
    assert "email" in user
    print("✅ Single user lookup by ID works correctly")


def test_search_filter_by_name(playwright: sync_playwright):
    """GET /users?search=John — results must all match the search term."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/users/search", params={"q": "John"})

    assert response.status == 200
    body = response.json()
    users = body["users"]
    print(f"Search 'John' returned {len(users)} user(s)")

    assert len(users) > 0, "Search for 'John' should return at least one result"

    for user in users:
        full_name = f"{user['firstName']} {user['lastName']}".lower()
        assert "john" in full_name, \
            f"User '{full_name}' doesn't match search term 'john'"

    print(f"✅ All {len(users)} search results contain 'John' in their name")
