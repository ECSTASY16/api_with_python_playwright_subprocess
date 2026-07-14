"""
CONCEPT: Authentication & Headers
API:     DummyJSON - https://dummyjson.com
         Free REST API with real JWT auth — no sign-up, no API key.

Auth flow:
  POST /auth/login  → returns { token, refreshToken, id, username, ... }
  GET  /auth/me     → returns the current user (requires Bearer token)

Pre-defined credentials that always work on DummyJSON:
  username: "emilys"   password: "emilyspass"

Tests:
  - Successful login returns a JWT token
  - Token is a non-empty string
  - Token is used in Authorization header to reach a protected endpoint
  - Wrong password → 400
  - Missing password field → 400
  - Response Content-Type is application/json
"""

from playwright.sync_api import sync_playwright

BASE_URL       = "https://dummyjson.com"
VALID_USERNAME = "emilys"
VALID_PASSWORD = "emilyspass"
WRONG_PASSWORD = "wrongpassword"


def test_login_returns_token(playwright: sync_playwright):
    """POST /auth/login with valid credentials → 200 + token in body."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    response = context.post("/auth/login",
                            data={"username": VALID_USERNAME,
                                  "password": VALID_PASSWORD},
                            headers={"Content-Type": "application/json"})

    print(f"Status : {response.status}")
    print(f"Body   : {response.json()}")

    assert response.status == 200, f"Expected 200, got {response.status}"
    body = response.json()
    assert "accessToken" in body,          "Login response must include a 'accessToken'"
    assert isinstance(body["accessToken"], str)
    assert len(body["accessToken"]) > 0,   "Token must not be empty"
    print(f"✅ Login succeeded, accessToken: {body['accessToken'][:30]}...")
    print(f"Access Token: {body['accessToken']}")

def test_token_used_in_subsequent_request(playwright: sync_playwright):
    """
    Login → extract token → pass it as Bearer in the next request.
    GET /auth/me is a protected endpoint that returns the current user.
    """
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    # Step 1 — authenticate
    login_resp = context.post("/auth/login",
                              data={"username": VALID_USERNAME,
                                    "password": VALID_PASSWORD},
                              headers={"Content-Type": "application/json"})
    assert login_resp.status == 200
    token = login_resp.json()["accessToken"]
    print(f"Acquired token: {token[:30]}...")

    # Step 2 — call protected endpoint with the token
    me_resp = context.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    print(f"Protected request status: {me_resp.status}")
    print(f"Current user: {me_resp.json().get('username')}")

    assert me_resp.status == 200
    user = me_resp.json()
    assert user["username"] == VALID_USERNAME, \
        f"Expected username '{VALID_USERNAME}', got '{user['username']}'"
    print("✅ Token passed in Authorization header, protected endpoint returned current user")


def test_login_wrong_password_returns_400(playwright: sync_playwright):
    """POST /auth/login with wrong password → 400 + error in body."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    response = context.post("/auth/login",
                            data={"username": VALID_USERNAME,
                                  "password": WRONG_PASSWORD},
                            headers={"Content-Type": "application/json"})

    print(f"Status: {response.status}, Body: {response.json()}")
    assert response.status == 400, f"Expected 400, got {response.status}"
    assert "message" in response.json()
    print(f"✅ Wrong password returns 400: {response.json()['message']}")


def test_login_missing_password_returns_400(playwright: sync_playwright):
    """POST /auth/login without password field → 400."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    response = context.post("/auth/login",
                            data={"username": VALID_USERNAME},
                            headers={"Content-Type": "application/json"})

    print(f"Status: {response.status}, Body: {response.json()}")
    assert response.status == 400
    print(f"✅ Missing password returns 400: {response.json().get('message')}")


def test_protected_endpoint_without_token_returns_401(playwright: sync_playwright):
    """GET /auth/me without Authorization header → 401 Unauthorized."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    response = context.get("/auth/me")

    print(f"Status: {response.status}, Body: {response.json()}")
    assert response.status == 401, \
        f"Expected 401 for missing token, got {response.status}"
    print("✅ No token returns 401")


def test_response_headers_contain_json_content_type(playwright: sync_playwright):
    """Verify the API returns application/json Content-Type."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/users/1")

    content_type = response.headers.get("content-type", "")
    print(f"Content-Type: {content_type}")

    assert "application/json" in content_type, \
        f"Expected application/json, got: {content_type}"
    print("✅ Response Content-Type is application/json")
