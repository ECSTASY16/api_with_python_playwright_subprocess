# Senior QA Engineer — Interview Questions & Answers

> Covers API Testing, Test Automation, Frameworks, CI/CD, Strategy, and Behavioral topics.
> Examples are drawn from real-world API testing scenarios (REST, Playwright, pytest, Allure).

---

## Table of Contents
1. [API Testing Fundamentals](#1-api-testing-fundamentals)
2. [REST API & HTTP Protocol](#2-rest-api--http-protocol)
3. [Test Automation & Frameworks](#3-test-automation--frameworks)
4. [Playwright for API Testing](#4-playwright-for-api-testing)
5. [pytest — Advanced Usage](#5-pytest--advanced-usage)
6. [Test Design & Strategy](#6-test-design--strategy)
7. [CI/CD & DevOps Integration](#7-cicd--devops-integration)
8. [Reporting & Observability (Allure)](#8-reporting--observability-allure)
9. [Performance & Security Testing](#9-performance--security-testing)
10. [Behavioral & Leadership Questions](#10-behavioral--leadership-questions)

---

## 1. API Testing Fundamentals

---

### Q1. What is the difference between Unit, Integration, and API testing?

**Answer:**

| Layer | Scope | Example |
|---|---|---|
| Unit | Single function/method in isolation | Testing a `calculate_tax()` function |
| Integration | Interaction between 2+ modules | Service A calling Service B's DB |
| API | Full HTTP request/response cycle | `GET /api/users` returns correct JSON |

API testing sits at the **integration boundary** — it validates contracts between client and server without needing a UI.

---

### Q2. What do you validate in an API response?

**Answer:** A thorough API test should validate:

1. **Status code** — correct HTTP code for the scenario
2. **Response body** — correct fields, values, data types
3. **Headers** — `Content-Type`, `Authorization`, cache headers
4. **Response time** — within acceptable SLA
5. **Schema** — structure matches the contract (JSON Schema)
6. **Error messages** — meaningful and consistent for failure cases

**Example from project:**
```python
assert response.status == 200
assert response.status_text == "OK"
products = response.json()
assert products[0].get("category") == "fresh-produce"
```

---

### Q3. What is the difference between PATCH and PUT?

**Answer:**

| Method | Behavior | Use Case |
|---|---|---|
| `PUT` | Replaces the entire resource | Update all fields of a user |
| `PATCH` | Partially updates a resource | Update only `lastName` of a user |

**Example:**
```python
# PATCH — only sends changed field
payload = { "lastName": "Smith" }
response = context.patch("http://localhost:8080/api/users/10", data=payload)

# PUT — must send entire object
payload = { "firstName": "John", "lastName": "Smith", "email": "j@x.com" }
response = context.put("http://localhost:8080/api/users/10", data=payload)
```

Sending a `PUT` with partial data may **nullify** missing fields depending on the API implementation.

---

### Q4. What HTTP status codes should a QA engineer know deeply?

**Answer:**

| Code | Meaning | When to assert |
|---|---|---|
| 200 | OK | Successful GET |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE |
| 304 | Not Modified | Cached resource unchanged |
| 400 | Bad Request | Invalid request body |
| 401 | Unauthorized | Missing/invalid token |
| 403 | Forbidden | Authenticated but no permission |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Duplicate resource |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server-side bug |

**Pro tip:** Always assert exact status codes, not just `2xx`. A `204` vs `200` distinction matters in contract testing.

---

### Q5. What is idempotency and why does it matter in API testing?

**Answer:**
An operation is **idempotent** if calling it multiple times produces the same result.

| Method | Idempotent? | Why |
|---|---|---|
| GET | Yes | Read-only |
| PUT | Yes | Replaces resource with same data |
| DELETE | Yes | Deleting already-deleted = 404, state unchanged |
| POST | No | Each call creates a new resource |
| PATCH | Not guaranteed | Depends on implementation |

**Test implication:** For `DELETE`, calling it twice should return `404` on the second call — not `500`. This is a common regression target.

```python
# First delete
response = context.delete("http://localhost:8080/api/users/12")
assert response.status == 204

# Second delete — idempotency check
response2 = context.delete("http://localhost:8080/api/users/12")
assert response2.status == 404
```

---

## 2. REST API & HTTP Protocol

---

### Q6. What is the difference between Authentication and Authorization?

**Answer:**

- **Authentication** — *Who are you?* (verifying identity) — e.g., login with username/password, JWT token
- **Authorization** — *What can you do?* (verifying permissions) — e.g., user can read but not delete

**Testing approach:**
```python
# 401 — no token provided
response = context.get("/api/admin/users")
assert response.status == 401

# 403 — token valid but role insufficient
headers = {"Authorization": "Bearer <viewer_token>"}
response = context.delete("/api/admin/users/1", headers=headers)
assert response.status == 403
```

---

### Q7. What is JSON Schema validation and how do you implement it?

**Answer:**
JSON Schema defines the **contract** of an API response — field names, types, required fields, formats. It catches breaking changes early.

```python
import jsonschema

schema = {
    "type": "object",
    "required": ["id", "firstName", "lastName", "email"],
    "properties": {
        "id":        {"type": "integer"},
        "firstName": {"type": "string"},
        "lastName":  {"type": "string"},
        "email":     {"type": "string", "format": "email"}
    }
}

user = response.json()
jsonschema.validate(instance=user, schema=schema)  # raises if invalid
```

This prevents silent contract breaks where a field is renamed or removed by the backend team.

---

### Q8. How do you test pagination in an API?

**Answer:**
Pagination testing should cover:

1. **Default page size** — first call returns expected count
2. **Page navigation** — `page=2` returns next set
3. **Boundary** — last page has fewer or equal items
4. **Out of range** — `page=9999` returns empty array, not 500
5. **Total count consistency** — `total` field matches actual records

```python
response = context.get("/api/users?page=1&limit=10")
data = response.json()
assert len(data["users"]) == 10
assert data["total"] >= 10

# Boundary
last_page = context.get(f"/api/users?page={data['totalPages']}&limit=10")
assert response.status == 200
assert len(last_page.json()["users"]) <= 10
```

---

## 3. Test Automation & Frameworks

---

### Q9. What is a Page Object Model (POM) and can it apply to API testing?

**Answer:**
POM is a design pattern that abstracts the interaction layer from the test logic. In UI testing it maps to pages; in API testing it maps to **service/endpoint classes**.

**API Service Object example:**
```python
# services/user_service.py
class UserService:
    def __init__(self, context):
        self.context = context
        self.base = "http://localhost:8080/api/users"

    def create(self, payload):
        return self.context.post(self.base, data=payload,
                                 headers={"Content-Type": "application/json"})

    def get_all(self):
        return self.context.get(self.base)

    def get_by_id(self, user_id):
        return self.context.get(f"{self.base}/{user_id}")

    def update(self, user_id, payload):
        return self.context.patch(f"{self.base}/{user_id}", data=payload,
                                  headers={"Content-Type": "application/json"})

    def delete(self, user_id):
        return self.context.delete(f"{self.base}/{user_id}")
```

**Test stays clean:**
```python
def test_create_user(playwright):
    svc = UserService(playwright.request.new_context())
    response = svc.create({"firstName": "John", "lastName": "Doe", "email": "j@x.com"})
    assert response.status == 201
```

---

### Q10. What is the difference between data-driven and keyword-driven testing?

**Answer:**

| Approach | Description | Example Tool |
|---|---|---|
| **Data-driven** | Same test logic, different input datasets | `@pytest.mark.parametrize` |
| **Keyword-driven** | Test steps defined as reusable keywords | Robot Framework |
| **Hybrid** | Combines both | Pytest + fixtures + parametrize |

**Data-driven with pytest:**
```python
import pytest

users = [
    ("john@x.com", "John", "Doe"),
    ("jane@x.com", "Jane", "Smith"),
    ("bad-email",  "No",   "Email"),  # negative case
]

@pytest.mark.parametrize("email,first,last", users)
def test_create_user(playwright, email, first, last):
    payload = {"email": email, "firstName": first, "lastName": last}
    response = playwright.request.new_context().post(
        "http://localhost:8080/api/users",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    if "bad-email" in email:
        assert response.status == 400
    else:
        assert response.status == 201
```

---

### Q11. How do you handle test data setup and teardown in API tests?

**Answer:**
Use **pytest fixtures** with `yield` for setup/teardown:

```python
import pytest
from faker import Faker

fake = Faker()

@pytest.fixture(scope="function")
def created_user(playwright):
    """Creates a user before test and deletes after."""
    context = playwright.request.new_context()
    payload = {
        "email": fake.email(),
        "firstName": fake.first_name(),
        "lastName": fake.last_name()
    }
    response = context.post(
        "http://localhost:8080/api/users",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    assert response.status == 201
    user_id = response.json()["id"]

    yield {"id": user_id, "payload": payload, "context": context}

    # Teardown — runs even if test fails
    context.delete(f"http://localhost:8080/api/users/{user_id}")


def test_update_user(created_user):
    context = created_user["context"]
    user_id = created_user["id"]
    response = context.patch(
        f"http://localhost:8080/api/users/{user_id}",
        data={"lastName": "Updated"},
        headers={"Content-Type": "application/json"}
    )
    assert response.status in (200, 201, 204)
```

**Fixture scopes:** `function` (default), `class`, `module`, `session` — choose based on cost of setup.

---

### Q12. What is the difference between `conftest.py` and a regular test file?

**Answer:**
`conftest.py` is a **pytest-specific configuration file** automatically discovered by pytest. It holds shared fixtures, hooks, and plugins without needing explicit imports.

```
CRUD_OP/
├── conftest.py          ← shared fixtures available to all tests
├── Test_PostReq.py
├── test_GetReq.py
└── test_DeleteReq.py
```

```python
# conftest.py
import pytest

@pytest.fixture(scope="session")
def api_context(playwright):
    context = playwright.request.new_context(
        base_url="http://localhost:8080"
    )
    yield context
    context.dispose()
```

All test files in the directory can use `api_context` without importing it.

---

## 4. Playwright for API Testing

---

### Q13. Why would you use Playwright for API testing instead of requests or httpx?

**Answer:**

| Feature | Playwright | requests/httpx |
|---|---|---|
| Shared session/cookies with UI | Yes | No |
| Built-in retry/waiting | Yes | No |
| HAR recording | Yes | No |
| Browser + API in same test | Yes | No |
| Async support | Yes (async API) | httpx: yes |
| Lightweight for pure API | Heavier | Lighter |

**Best use case for Playwright API:** When you need to **combine UI and API** in the same test — e.g., log in via UI, then validate API state.

```python
def test_create_and_verify(page, playwright):
    # API: create user
    context = playwright.request.new_context()
    response = context.post("/api/users", data={...})
    user_id = response.json()["id"]

    # UI: verify it appears in the admin panel
    page.goto(f"/admin/users/{user_id}")
    expect(page.locator(".user-name")).to_be_visible()
```

---

### Q14. What is `new_context()` in Playwright and when would you use `base_url`?

**Answer:**
`new_context()` creates an isolated HTTP session with its own cookies, headers, and state.

`base_url` avoids repeating the host in every call:

```python
# Without base_url
context.get("http://localhost:8080/api/users")
context.get("http://localhost:8080/api/products")

# With base_url
context = playwright.request.new_context(base_url="http://localhost:8080")
context.get("/api/users")      # cleaner
context.get("/api/products")
```

Use multiple contexts to simulate **multiple user sessions** simultaneously:
```python
admin_ctx  = playwright.request.new_context(base_url="http://localhost:8080")
viewer_ctx = playwright.request.new_context(base_url="http://localhost:8080")
```

---

### Q15. How do you handle authentication tokens in Playwright API tests?

**Answer:**

```python
@pytest.fixture(scope="session")
def auth_context(playwright):
    context = playwright.request.new_context(base_url="http://localhost:8080")

    # Login and get token
    response = context.post("/api/auth/login", data={
        "username": "admin",
        "password": "secret"
    })
    assert response.status == 200
    token = response.json()["token"]

    # Set token on all future requests
    auth_ctx = playwright.request.new_context(
        base_url="http://localhost:8080",
        extra_http_headers={"Authorization": f"Bearer {token}"}
    )
    yield auth_ctx
    auth_ctx.dispose()
```

---

## 5. pytest — Advanced Usage

---

### Q16. What are pytest markers and how do you use them?

**Answer:**
Markers tag tests for selective execution.

```python
# pytest.ini
[pytest]
markers =
    smoke: fast critical path tests
    regression: full regression suite
    negative: negative/error scenarios
```

```python
import pytest

@pytest.mark.smoke
def test_get_users(playwright):
    ...

@pytest.mark.regression
@pytest.mark.negative
def test_create_user_invalid_email(playwright):
    ...
```

```bash
pytest -m smoke               # run only smoke tests
pytest -m "regression and not negative"
pytest -m "smoke or regression"
```

---

### Q17. How do you skip a test or mark it as expected to fail?

**Answer:**

```python
import pytest

@pytest.mark.skip(reason="API endpoint not yet deployed")
def test_new_feature():
    ...

@pytest.mark.skipif(condition=True, reason="Only runs in staging")
def test_staging_only():
    ...

@pytest.mark.xfail(reason="Known bug BUG-123, fix in next sprint")
def test_known_bug():
    response = context.get("/api/broken-endpoint")
    assert response.status == 200  # currently returns 500
```

`xfail` is important for Sr QA: it documents known failures without blocking the pipeline.

---

### Q18. How do you run tests in parallel with pytest?

**Answer:**
Use `pytest-xdist`:

```bash
pip install pytest-xdist
pytest -n 4 CRUD_OP/          # run with 4 parallel workers
pytest -n auto                 # auto-detect CPU cores
```

**Considerations for API tests in parallel:**
- Tests must be **independent** — no shared mutable state
- Use unique test data per test (e.g., `Faker` generates unique emails)
- Database cleanup must be per-test, not global
- Rate-limited APIs may need throttling: `pytest -n 2`

---

## 6. Test Design & Strategy

---

### Q19. How do you approach testing a brand-new API endpoint with no documentation?

**Answer:**
A Sr QA should follow a **structured exploratory approach**:

1. **Discover** — What HTTP method? What URL? What headers expected?
2. **Happy path** — Send a valid request, validate 2xx response and body
3. **Boundary values** — Min/max length strings, zero, negative numbers
4. **Required fields** — Remove each required field one by one → expect 400/422
5. **Data types** — Send string where integer expected → expect 400
6. **Auth** — No token → 401, wrong role → 403
7. **Duplicates** — Create same resource twice → expect 409
8. **Large payloads** — Send 10MB body → expect 413 or graceful rejection
9. **SQL/XSS injection** — `"; DROP TABLE users; --` in text fields
10. **Document findings** — Create test cases from discoveries

---

### Q20. What is Boundary Value Analysis and Equivalence Partitioning?

**Answer:**

**Equivalence Partitioning** — divide inputs into classes where behavior is the same. Test one value per class.

**Boundary Value Analysis** — test at the edges of each partition.

**Example — API accepts age between 18 and 65:**

| Partition | Values to test |
|---|---|
| Below valid (invalid) | 0, 17 |
| **Boundary** | **17, 18, 65, 66** |
| Valid | 25, 40 |
| Above valid (invalid) | 66, 100 |

```python
@pytest.mark.parametrize("age,expected_status", [
    (17,  400),  # below boundary
    (18,  201),  # lower boundary — valid
    (40,  201),  # mid range
    (65,  201),  # upper boundary — valid
    (66,  400),  # above boundary
    (-1,  400),  # negative
    (0,   400),  # zero
])
def test_create_user_age_boundary(playwright, age, expected_status):
    response = playwright.request.new_context().post(
        "/api/users",
        data={"age": age, ...}
    )
    assert response.status == expected_status
```

---

### Q21. How do you decide what NOT to automate?

**Answer:**
A Sr QA must balance automation ROI:

**Don't automate when:**
- Test runs once (one-off investigation)
- UI/API changes very frequently (high maintenance cost)
- Setup is more expensive than the test value
- Exploratory testing — human intuition is irreplaceable
- Tests that require human judgment (UX, visual aesthetics)

**Automate when:**
- Tests run in every CI pipeline (smoke, regression)
- Data-driven scenarios with many combinations
- Performance baselines
- Contract/schema validation

**Rule of thumb:** If a test will run > 10 times over its lifetime, automate it.

---

### Q22. What is Contract Testing and how does it differ from Integration Testing?

**Answer:**

| | Contract Testing | Integration Testing |
|---|---|---|
| Focus | API interface agreement | Runtime behavior between systems |
| Speed | Fast (no real service needed) | Slow (real services needed) |
| Tool | Pact, Spring Cloud Contract | pytest, Postman |
| Catches | Schema breaks, field renames | Logic bugs, data issues |
| When | At build time | At deployment time |

**Contract Testing** verifies the **agreement (contract)** between consumer and provider independently. The consumer defines what it expects; the provider verifies it can satisfy that expectation — without them running simultaneously.

---

## 7. CI/CD & DevOps Integration

---

### Q23. How do you integrate pytest API tests into a CI/CD pipeline?

**Answer:**

**GitHub Actions example:**
```yaml
# .github/workflows/api-tests.yml
name: API Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'

      - name: Install dependencies
        run: |
          pip install pytest playwright pytest-playwright faker allure-pytest
          playwright install

      - name: Run API tests
        run: pytest -v --alluredir=allure_results CRUD_OP/

      - name: Upload Allure results
        uses: actions/upload-artifact@v3
        with:
          name: allure-results
          path: allure_results/
```

**Key CI/CD principles for QA:**
- Tests should be **environment-agnostic** (use env vars for base URL)
- Fast feedback — smoke tests on every PR, full regression nightly
- Fail fast — if smoke fails, skip regression
- Never commit secrets in test code

---

### Q24. How do you manage environment-specific configurations in test automation?

**Answer:**

```python
# conftest.py
import os
import pytest

@pytest.fixture(scope="session")
def base_url():
    env = os.getenv("TEST_ENV", "local")
    urls = {
        "local":   "http://localhost:8080",
        "staging": "https://staging.api.myapp.com",
        "prod":    "https://api.myapp.com"
    }
    return urls[env]
```

```bash
TEST_ENV=staging pytest -v CRUD_OP/
TEST_ENV=prod    pytest -v -m smoke CRUD_OP/   # only smoke on prod
```

Never hardcode URLs or credentials in test files — use `.env` files + `python-dotenv`.

---

## 8. Reporting & Observability (Allure)

---

### Q25. How do you make Allure reports more useful beyond just pass/fail?

**Answer:**
Add context to every test using Allure annotations:

```python
import allure

@allure.feature("User Management")
@allure.story("Create User")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_user(playwright):
    with allure.step("Send POST request to create user"):
        payload = {"firstName": "John", "lastName": "Doe", "email": "j@x.com"}
        response = playwright.request.new_context().post(
            "http://localhost:8080/api/users",
            data=payload,
            headers={"Content-Type": "application/json"}
        )

    with allure.step("Assert status code is 201"):
        assert response.status == 201

    with allure.step("Attach response body"):
        allure.attach(response.text(), name="Response Body",
                      attachment_type=allure.attachment_type.JSON)
```

**Severity levels:** `BLOCKER > CRITICAL > NORMAL > MINOR > TRIVIAL`

Generate and serve:
```bash
pytest --alluredir=allure_results CRUD_OP/
allure serve allure_results
```

---

## 9. Performance & Security Testing

---

### Q26. How do you do basic performance testing on an API?

**Answer:**
For baseline checks within pytest:

```python
import time

def test_response_time(playwright):
    start = time.time()
    response = playwright.request.new_context().get(
        "http://localhost:8080/api/users"
    )
    elapsed = (time.time() - start) * 1000  # ms

    assert response.status == 200
    assert elapsed < 500, f"Response too slow: {elapsed:.0f}ms"
```

For **load testing**, use dedicated tools:
- **Locust** — Python-based, scriptable
- **k6** — JavaScript, CI-friendly
- **Artillery** — YAML-based, easy ramp-up

**Key metrics to capture:**
- Average response time (p50)
- 95th/99th percentile (p95, p99)
- Throughput (req/sec)
- Error rate under load

---

### Q27. What security tests should a QA engineer perform on APIs?

**Answer:**

| Attack | Test | Expected Result |
|---|---|---|
| SQL Injection | `lastName = "'; DROP TABLE users;--"` | 400, no DB error |
| XSS | `firstName = "<script>alert(1)</script>"` | Input sanitized in response |
| Broken Auth | Call protected endpoint without token | 401 |
| Privilege Escalation | User A accesses User B's data | 403 |
| Mass Assignment | Send `{"role": "admin"}` on user update | Field ignored |
| Rate Limiting | 1000 requests in 1 second | 429 Too Many Requests |
| Large Payload | Send 50MB body | 413 or graceful rejection |

```python
@pytest.mark.parametrize("injection", [
    "'; DROP TABLE users; --",
    "\" OR \"1\"=\"1",
    "<script>alert('xss')</script>",
    "../../../etc/passwd",
])
def test_injection_resilience(playwright, injection):
    response = playwright.request.new_context().post(
        "http://localhost:8080/api/users",
        data={"firstName": injection, "lastName": "Test", "email": "t@t.com"},
        headers={"Content-Type": "application/json"}
    )
    assert response.status in (201, 400)  # not 500
    assert "DROP TABLE" not in response.text()
    assert "<script>" not in response.text()
```

---

## 10. Behavioral & Leadership Questions

---

### Q28. How do you handle pushback from developers who say "that's not a bug, it's by design"?

**Answer (STAR format):**

**Approach:**
1. Separate **opinion** from **evidence** — show the requirement or acceptance criteria
2. Involve the **product owner** if there's ambiguity in the spec
3. Ask: "What would the user experience if this happens in production?"
4. If truly by design, document it in the test as a known behavior

**Key principle:** A Sr QA is not adversarial — the goal is shared quality. Log it, communicate with data, escalate respectfully.

---

### Q29. How do you prioritize what to test when there is never enough time?

**Answer:**
Use **risk-based testing**:

1. **Impact × Probability** — High business impact + high change frequency = test first
2. **Critical paths** — Payment, authentication, data creation flows
3. **Recent changes** — Focus regression on modified code
4. **Customer-reported areas** — Historical bug hotspots
5. **Integration points** — 3rd party APIs, microservice boundaries

**Practical strategy:**
- Smoke (5%) → Critical (20%) → Regression (75%)
- Automate the bottom 80% of stable tests
- Manual exploratory for the top 20% of new/risky features

---

### Q30. How do you mentor junior QA engineers?

**Answer:**
A Sr QA's value multiplies through the team:

1. **Pair testing** — Work alongside juniors on complex scenarios, explain the "why"
2. **Code reviews** — Review test code for readability, coverage, and maintainability
3. **Test case templates** — Establish standards for what a good test case looks like
4. **Blameless postmortems** — When bugs escape to prod, focus on process gaps, not people
5. **Knowledge sharing** — Regular sessions: "here's a tricky edge case I found and how"
6. **Encourage ownership** — Let juniors own features end-to-end with guidance

---

### Q31. A critical bug is found in production 30 minutes before a release. What do you do?

**Answer:**
This is a judgment and communication question:

1. **Assess severity immediately** — Is this a blocker? What is the blast radius?
2. **Reproduce and document** — Steps, environment, screenshot/logs
3. **Notify stakeholders immediately** — Don't wait; bring PM, dev lead, release manager into a call
4. **Options to present:**
   - **Hotfix** — Can it be fixed and tested in 30 min? (rarely realistic)
   - **Feature flag / kill switch** — Disable the feature, release rest
   - **Rollback** — Revert to previous stable release
   - **Accept risk** — Business decides to release with known issue + workaround doc
5. **Document decision** — Whatever is decided, record it with rationale
6. **Post-release** — Conduct a retrospective on why this wasn't caught earlier

---

### Q32. How do you measure the quality of a test suite itself?

**Answer:**
A test suite can also be tested:

| Metric | How to Measure | Target |
|---|---|---|
| Code coverage | `pytest-cov` | 80%+ for critical paths |
| Flakiness rate | Track pass/fail over 10+ runs | < 2% |
| Test execution time | CI timing | Smoke < 5min, Regression < 30min |
| Defect escape rate | Bugs found in prod / total bugs | Trending downward |
| Test maintenance cost | Time spent fixing tests vs writing new | Low ratio |
| False positives | Tests failing due to environment, not bugs | Near zero |

```bash
# Generate coverage report
pytest --cov=src --cov-report=html CRUD_OP/
```

---

## Quick Reference — Cheat Sheet

```
REST Methods:    GET(read) POST(create) PUT(replace) PATCH(partial) DELETE(remove)
Status Groups:   1xx(info) 2xx(success) 3xx(redirect) 4xx(client err) 5xx(server err)
Test Types:      Functional, Integration, Contract, Performance, Security, Exploratory
pytest CLI:      -v(verbose) -s(print) -k(filter) -m(marker) -n(parallel) --lf(last failed)
Allure:          pytest --alluredir=results / allure serve results
Fixture scopes:  function < class < module < session
```

---

*Prepared for Senior QA Engineer interview preparation.*
*Stack reference: Python, pytest, Playwright, Faker, Allure*