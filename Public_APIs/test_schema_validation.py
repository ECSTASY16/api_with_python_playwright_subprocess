"""
CONCEPT: Schema / Response Structure Validation
API:     JSONPlaceholder - https://jsonplaceholder.typicode.com

Why it matters:
  APIs can change silently — a field can be renamed or removed.
  Schema validation catches these regressions before they break consumers.

Tests:
  - Validate exact field names and data types for a single post
  - Validate every item in a list has the required shape
  - Validate nested resource (post → comments)
"""

from playwright.sync_api import sync_playwright


BASE_URL = "https://jsonplaceholder.typicode.com"

# ── Schema definitions ────────────────────────────────────────────────────────

POST_SCHEMA = {
    "userId": int,
    "id":     int,
    "title":  str,
    "body":   str,
}

COMMENT_SCHEMA = {
    "postId": int,
    "id":     int,
    "name":   str,
    "email":  str,
    "body":   str,
}

USER_SCHEMA = {
    "id":       int,
    "name":     str,
    "username": str,
    "email":    str,
    "phone":    str,
    "website":  str,
}


def validate_schema(obj: dict, schema: dict, context_label: str = ""):
    """Assert that obj contains every key in schema with the correct type."""
    for field, expected_type in schema.items():
        assert field in obj, \
            f"[{context_label}] Missing field: '{field}'"
        assert isinstance(obj[field], expected_type), \
            (f"[{context_label}] Field '{field}' expected {expected_type.__name__}, "
             f"got {type(obj[field]).__name__}")


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_single_post_schema(playwright: sync_playwright):
    """GET /posts/1 — validate that the response matches POST_SCHEMA."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/posts/1")

    assert response.status == 200
    post = response.json()
    print(f"Post: {post}")

    validate_schema(post, POST_SCHEMA, context_label="posts/1")
    print("✅ Post schema is valid")


def test_posts_list_schema(playwright: sync_playwright):
    """GET /posts — every item in the list must match POST_SCHEMA."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/posts")

    assert response.status == 200
    posts = response.json()

    assert isinstance(posts, list),  "Response should be a JSON array"
    assert len(posts) > 0,           "Posts list should not be empty"
    print(f"Total posts: {len(posts)}")

    for post in posts:
        validate_schema(post, POST_SCHEMA, context_label=f"post id={post.get('id')}")

    print("✅ All posts match the expected schema")


def test_comments_nested_schema(playwright: sync_playwright):
    """GET /posts/1/comments — comments are a nested resource under a post."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/posts/1/comments")

    assert response.status == 200
    comments = response.json()

    assert isinstance(comments, list)
    assert len(comments) > 0
    print(f"Comments on post 1: {len(comments)}")

    for comment in comments:
        validate_schema(comment, COMMENT_SCHEMA,
                        context_label=f"comment id={comment.get('id')}")
        # Every comment must belong to post 1
        assert comment["postId"] == 1, \
            f"Comment {comment['id']} has wrong postId: {comment['postId']}"

    print("✅ All comments match the expected schema and belong to post 1")


def test_user_schema(playwright: sync_playwright):
    """GET /users/1 — validate a more complex user object."""
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)
    response = context.get("/users/1")

    assert response.status == 200
    user = response.json()
    print(f"User: {user}")

    validate_schema(user, USER_SCHEMA, context_label="users/1")

    # Nested object check — address and company should exist
    assert "address" in user,  "User should have an 'address' object"
    assert "company" in user,  "User should have a 'company' object"
    assert "geo" in user["address"], "Address should contain 'geo' coordinates"

    print("✅ User schema including nested objects is valid")
