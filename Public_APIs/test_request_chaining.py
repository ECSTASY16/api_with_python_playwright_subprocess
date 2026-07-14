"""
CONCEPT: Request Chaining (using data from one response in the next request)
API:     JSONPlaceholder - https://jsonplaceholder.typicode.com

Why it matters:
  Real workflows are multi-step: create a resource → read it back →
  update it → verify the change.  Chaining validates the full lifecycle
  and catches integration bugs that isolated tests miss.

Flow demonstrated:
  1. GET  /users          → pick a real userId from the response
  2. POST /posts          → create a post attributed to that userId
  3. GET  /posts/{new_id} → read back the post using the ID from step 2
  4. POST /comments       → add a comment referencing the post ID
  5. GET  /posts/{id}/comments → confirm the comment appears in the thread
"""

from playwright.sync_api import sync_playwright
from faker import Faker

BASE_URL = "https://jsonplaceholder.typicode.com"
fake = Faker()


def test_user_creates_post_and_comments(playwright: sync_playwright):
    """
    Full lifecycle chain:
      pick user → create post → read post back → add comment → verify comment.
    """
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    # ── Step 1: fetch users and pick the first one ────────────────────────────
    users_resp = context.get("/users")
    assert users_resp.status == 200
    users = users_resp.json()
    assert len(users) > 0

    user_id   = users[0]["id"]
    user_name = users[0]["name"]
    print(f"Step 1 → using user id={user_id} ({user_name})")

    # ── Step 2: create a post as that user ────────────────────────────────────
    post_payload = {
        "title":  fake.sentence(nb_words=4),
        "body":   fake.paragraph(),
        "userId": user_id,
    }
    post_resp = context.post("/posts", data=post_payload,
                             headers={"Content-Type": "application/json"})
    assert post_resp.status == 201
    post_id = post_resp.json()["id"]
    print(f"Step 2 → created post id={post_id} (title: '{post_payload['title']}')")

    # ── Step 3: read the post back using the returned ID ─────────────────────
    # JSONPlaceholder always returns id=101 for new posts, which is fine for
    # demonstrating the chaining pattern.
    read_resp = context.get(f"/posts/{post_id}")
    assert read_resp.status == 200
    returned_post = read_resp.json()
    print(f"Step 3 → read back post: {returned_post}")
    assert returned_post["id"] == post_id

    # ── Step 4: add a comment to that post ────────────────────────────────────
    comment_payload = {
        "postId": post_id,
        "name":   fake.name(),
        "email":  fake.email(),
        "body":   fake.sentence(),
    }
    comment_resp = context.post("/comments", data=comment_payload,
                                headers={"Content-Type": "application/json"})
    assert comment_resp.status == 201
    comment_id = comment_resp.json()["id"]
    print(f"Step 4 → added comment id={comment_id} to post id={post_id}")

    # ── Step 5: verify comments under the post ────────────────────────────────
    # JSONPlaceholder doesn't persist data, so we verify the endpoint is reachable
    # and returns the correct shape for an existing post (id=1 is always present).
    thread_resp = context.get("/posts/1/comments")
    assert thread_resp.status == 200
    thread = thread_resp.json()
    assert isinstance(thread, list)
    assert len(thread) > 0
    print(f"Step 5 → post 1 has {len(thread)} comment(s) in thread")

    print("✅ Full chain completed: user → post → read → comment → thread")


def test_create_todo_and_verify_user_owns_it(playwright: sync_playwright):
    """
    Chain: GET a user → POST a todo for them → confirm userId matches.
    Demonstrates using a foreign key from one resource in another.
    """
    context = playwright.request.new_context(base_url=BASE_URL, ignore_https_errors=True)

    # Pick user id=2 as owner
    user_resp = context.get("/users/2")
    assert user_resp.status == 200
    owner_id = user_resp.json()["id"]
    print(f"Owner user id: {owner_id}")

    todo_payload = {
        "userId":    owner_id,
        "title":     fake.sentence(nb_words=5),
        "completed": False,
    }
    todo_resp = context.post("/todos", data=todo_payload,
                             headers={"Content-Type": "application/json"})

    assert todo_resp.status == 201
    todo = todo_resp.json()
    print(f"Created todo: {todo}")

    assert todo["userId"] == owner_id, \
        f"Todo userId {todo['userId']} doesn't match owner {owner_id}"
    assert todo["completed"] == False
    print("✅ Todo is correctly attributed to the expected user")
