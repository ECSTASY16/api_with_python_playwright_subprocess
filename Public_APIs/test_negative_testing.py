"""
CONCEPT: Negative Testing & Error Handling
APIs:    JSONPlaceholder - https://jsonplaceholder.typicode.com
         DummyJSON       - https://dummyjson.com

Why it matters:
  Happy-path tests only prove the API works when used correctly.
  Negative tests confirm the API rejects bad input gracefully —
  correct status codes, meaningful error messages, no server crashes.

Tests:
  - 404  — request a resource that doesn't exist
  - 400  — login with wrong password (DummyJSON)
  - 400  — login with missing password field (DummyJSON)
  - 401  — access a protected endpoint without a token (DummyJSON)
  - Content-Type check on error responses
  - No state bleed between a failed and a successful request
"""

from playwright.sync_api import sync_playwright

JP_BASE = "https://jsonplaceholder.typicode.com"
DJ_BASE = "https://dummyjson.com"


# ── 404 Tests ─────────────────────────────────────────────────────────────────

def test_get_nonexistent_post_returns_404(playwright: sync_playwright):
    """GET /posts/99999 — resource that doesn't exist should return 404."""
    context = playwright.request.new_context(base_url=JP_BASE, ignore_https_errors=True)
    response = context.get("/posts/99999")

    print(f"Status: {response.status}, Body: {response.text()}")
    assert response.status == 404, \
        f"Expected 404 for missing post, got {response.status}"
    print("✅ Non-existent post returns 404")


def test_get_nonexistent_user_dummyjson_returns_404(playwright: sync_playwright):
    """GET /users/0 on DummyJSON — IDs start at 1, so 0 does not exist."""
    context = playwright.request.new_context(base_url=DJ_BASE, ignore_https_errors=True)
    response = context.get("/users/0")

    print(f"Status: {response.status}, Body: {response.text()}")
    assert response.status == 404, \
        f"Expected 404, got {response.status}"
    print("✅ DummyJSON returns 404 for user id=0")


def test_get_nonexistent_comment_returns_404(playwright: sync_playwright):
    """GET /comments/99999 — out-of-range comment ID."""
    context = playwright.request.new_context(base_url=JP_BASE, ignore_https_errors=True)
    response = context.get("/comments/99999")

    print(f"Status: {response.status}")
    assert response.status == 404
    print("✅ Non-existent comment returns 404")


# ── 400 / Validation Tests ────────────────────────────────────────────────────

def test_login_wrong_password_returns_400(playwright: sync_playwright):
    """POST /auth/login with wrong password → 400 + message in body."""
    context = playwright.request.new_context(base_url=DJ_BASE, ignore_https_errors=True)
    response = context.post("/auth/login",
                            data={"username": "emilys",
                                  "password": "wrongpassword"},
                            headers={"Content-Type": "application/json"})

    print(f"Status: {response.status}, Body: {response.json()}")
    assert response.status == 400, f"Expected 400, got {response.status}"
    assert "message" in response.json(), "400 body should contain a 'message' field"
    print(f"✅ Wrong password returns 400: {response.json()['message']}")


def test_login_missing_password_returns_400(playwright: sync_playwright):
    """POST /auth/login without password field → 400."""
    context = playwright.request.new_context(base_url=DJ_BASE, ignore_https_errors=True)
    response = context.post("/auth/login",
                            data={"username": "emilys"},
                            headers={"Content-Type": "application/json"})

    print(f"Status: {response.status}, Body: {response.json()}")
    assert response.status == 400
    print(f"✅ Missing password returns 400: {response.json().get('message')}")


def test_protected_endpoint_without_token_returns_401(playwright: sync_playwright):
    """GET /auth/me without an Authorization header → 401 Unauthorized."""
    context = playwright.request.new_context(base_url=DJ_BASE, ignore_https_errors=True)
    response = context.get("/auth/me")

    print(f"Status: {response.status}, Body: {response.json()}")
    assert response.status == 401, \
        f"Expected 401 for missing token, got {response.status}"
    print("✅ No token returns 401")


# ── Response Body Assertions on Errors ───────────────────────────────────────

def test_404_body_is_json_for_jsonplaceholder(playwright: sync_playwright):
    """
    JSONPlaceholder returns {} (empty JSON) for 404s — not HTML or plain text.
    Verify Content-Type is still application/json.
    """
    context = playwright.request.new_context(base_url=JP_BASE, ignore_https_errors=True)
    response = context.get("/posts/99999")

    assert response.status == 404
    content_type = response.headers.get("content-type", "")
    print(f"Content-Type: {content_type}")
    assert "application/json" in content_type, \
        f"Expected JSON error body, got: {content_type}"
    print("✅ 404 response has JSON content-type (not HTML)")


def test_valid_request_after_failed_has_no_state_bleed(playwright: sync_playwright):
    """
    Confirm a valid request succeeds immediately after a failed one.
    Guards against error state leaking within the same context.
    """
    context = playwright.request.new_context(base_url=JP_BASE, ignore_https_errors=True)

    bad  = context.get("/posts/99999")
    good = context.get("/posts/1")

    assert bad.status  == 404
    assert good.status == 200
    assert good.json()["id"] == 1
    print("✅ Context is clean after a failed request — no state bleed")
