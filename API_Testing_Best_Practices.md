# Enterprise API Testing: Python + Playwright Best Practices

## Table of Contents
1. [Project Structure](#1-project-structure)
2. [Core Setup](#2-core-setup)
3. [Layered Testing Strategy](#3-layered-testing-strategy)
4. [Base API Client](#4-base-api-client)
5. [Configuration Management](#5-configuration-management)
6. [pytest.ini — Test Governance](#6-pytestini--test-governance)
7. [CI/CD Pipeline](#7-cicd-pipeline-github-actions)
8. [Key Enterprise Practices](#8-key-enterprise-practices)
9. [Maintenance Principles](#9-maintenance-principles)
10. [Recommended Stack](#10-recommended-stack)

---

## 1. Project Structure

```
api-tests/
├── config/
│   ├── settings.py          # Environment configs
│   └── environments/
│       ├── dev.env
│       ├── staging.env
│       └── prod.env
├── tests/
│   ├── functional/          # Happy path tests
│   ├── contract/            # Schema/contract validation
│   ├── integration/         # Cross-service tests
│   └── security/            # Auth, injection, etc.
├── fixtures/
│   ├── conftest.py          # Shared fixtures
│   └── data/                # Test data (JSON/YAML)
├── utils/
│   ├── api_client.py        # Base API client wrapper
│   ├── auth.py              # Auth helpers
│   └── assertions.py        # Custom assertion helpers
├── models/
│   └── schemas/             # Pydantic models / JSON schemas
├── reports/                 # Allure/HTML reports output
├── playwright.config.py
├── pytest.ini
└── requirements.txt
```

---

## 2. Core Setup

### `conftest.py` — Shared API Context

```python
import pytest
from playwright.sync_api import Playwright, APIRequestContext
from config.settings import Settings

@pytest.fixture(scope="session")
def settings():
    return Settings()  # Loads from .env based on ENV var

@pytest.fixture(scope="session")
def api_context(playwright: Playwright, settings) -> APIRequestContext:
    context = playwright.request.new_context(
        base_url=settings.base_url,
        extra_http_headers={
            "Content-Type": "application/json",
            "X-Request-ID": "test-suite",
        }
    )
    yield context
    context.dispose()

@pytest.fixture(scope="session")
def auth_token(api_context, settings):
    resp = api_context.post("/auth/token", data={
        "username": settings.test_user,
        "password": settings.test_password,
    })
    assert resp.ok
    return resp.json()["access_token"]

@pytest.fixture
def authed_context(playwright: Playwright, settings, auth_token):
    context = playwright.request.new_context(
        base_url=settings.base_url,
        extra_http_headers={"Authorization": f"Bearer {auth_token}"}
    )
    yield context
    context.dispose()
```

---

## 3. Layered Testing Strategy

### Layer 1: Contract / Schema Tests

```python
# tests/contract/test_users_contract.py
from pydantic import BaseModel, EmailStr

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    name: str
    role: str
    created_at: str

def test_get_user_contract(authed_context):
    resp = authed_context.get("/users/1")
    assert resp.status == 200
    # Schema validation — catches breaking changes early
    user = UserResponse(**resp.json())
    assert user.id == 1
```

### Layer 2: Functional Tests

```python
# tests/functional/test_users.py
import pytest

class TestUserCRUD:
    def test_create_user(self, authed_context, faker):
        payload = {"email": faker.email(), "name": faker.name(), "role": "viewer"}
        resp = authed_context.post("/users", data=payload)
        assert resp.status == 201
        body = resp.json()
        assert body["email"] == payload["email"]

    def test_get_nonexistent_user_returns_404(self, authed_context):
        resp = authed_context.get("/users/999999")
        assert resp.status == 404
        assert resp.json()["error"] == "User not found"

    @pytest.mark.parametrize("role", ["admin", "editor", "viewer"])
    def test_create_user_with_valid_roles(self, authed_context, role):
        resp = authed_context.post("/users", data={"role": role})
        assert resp.status == 201
```

### Layer 3: Auth & Security Tests

```python
# tests/security/test_auth.py
def test_unauthenticated_request_returns_401(api_context):
    resp = api_context.get("/users")
    assert resp.status == 401

def test_expired_token_returns_401(playwright, settings):
    ctx = playwright.request.new_context(
        base_url=settings.base_url,
        extra_http_headers={"Authorization": "Bearer expired.token.here"}
    )
    resp = ctx.get("/users")
    assert resp.status == 401
    ctx.dispose()

def test_sql_injection_in_query_param(authed_context):
    resp = authed_context.get("/users?name=' OR 1=1--")
    assert resp.status in (400, 422)  # Must NOT return 200
```

---

## 4. Base API Client

Centralize HTTP logic to avoid duplication and enable consistent logging.

```python
# utils/api_client.py
import logging
from playwright.sync_api import APIRequestContext

class APIClient:
    def __init__(self, context: APIRequestContext):
        self._ctx = context

    def get(self, path: str, **kwargs):
        resp = self._ctx.get(path, **kwargs)
        self._log(resp)
        return resp

    def post(self, path: str, payload: dict, **kwargs):
        resp = self._ctx.post(path, data=payload, **kwargs)
        self._log(resp)
        return resp

    def put(self, path: str, payload: dict, **kwargs):
        resp = self._ctx.put(path, data=payload, **kwargs)
        self._log(resp)
        return resp

    def delete(self, path: str, **kwargs):
        resp = self._ctx.delete(path, **kwargs)
        self._log(resp)
        return resp

    def _log(self, resp):
        logging.info(f"{resp.request.method} {resp.url} → {resp.status}")
```

---

## 5. Configuration Management

```python
# config/settings.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    base_url: str
    test_user: str
    test_password: str
    timeout_ms: int = 30000
    retry_count: int = 3

    class Config:
        env_file = f"config/environments/{os.getenv('ENV', 'dev')}.env"
```

### Example `.env` file

```env
# config/environments/staging.env
BASE_URL=https://api.staging.example.com
TEST_USER=test-service-account@example.com
TEST_PASSWORD=replace-with-secret-from-vault
TIMEOUT_MS=30000
RETRY_COUNT=3
```

> **Never commit `.env` files containing real credentials to source control.**

---

## 6. `pytest.ini` — Test Governance

```ini
[pytest]
markers =
    smoke: Fast critical-path tests (run on every commit)
    regression: Full suite (run nightly)
    contract: Schema/contract validation
    security: Security-focused tests
    slow: Tests exceeding 5s

addopts =
    --strict-markers
    --tb=short
    -q

timeout = 30
```

---

## 7. CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/api-tests.yml
name: API Tests

on:
  push:
  pull_request:
  schedule:
    - cron: '0 2 * * *'   # Nightly full regression

jobs:
  smoke:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Install Playwright browsers
        run: playwright install chromium

      - name: Run smoke tests
        run: pytest -m smoke --alluredir=reports/
        env:
          ENV: staging
          TEST_USER: ${{ secrets.TEST_USER }}
          TEST_PASSWORD: ${{ secrets.TEST_PASSWORD }}

      - name: Publish Allure Report
        uses: simple-elf/allure-report-action@v1
        if: always()
        with:
          allure_results: reports/
```

---

## 8. Key Enterprise Practices

| Practice | Implementation |
|---|---|
| **Test Isolation** | Each test creates and cleans up its own data. Never depend on pre-existing shared state. |
| **Parallel Execution** | Use `pytest-xdist` (`pytest -n auto`). Tests must be fully stateless. |
| **Retry on Flakes** | Use `pytest-rerunfailures` (`--reruns 2 --reruns-delay 1`). |
| **Reporting** | Allure or `pytest-html`. Always archive reports as CI artifacts. |
| **Secret Management** | Never hardcode credentials. Use environment variables and CI secret vaults. |
| **Dependency Pinning** | Pin exact versions in `requirements.txt` (`pip freeze > requirements.txt`). |
| **Test Data Management** | Use factories (`factory-boy`) or fixtures. Avoid shared mutable test data. |
| **Contract Testing** | Use Pact or Schemathesis for consumer-driven contract tests against the OpenAPI spec. |
| **Tagging Strategy** | Tag tests with `smoke`, `regression`, `contract`, `security` markers for selective runs. |

---

## 9. Maintenance Principles

1. **Triage flaky tests** — Mark as `@pytest.mark.flaky`, investigate and fix within the sprint. Never leave them silently skipped.
2. **API coverage review** — On every PR, ensure test coverage mirrors all OpenAPI spec endpoints.
3. **Schema drift detection** — Run contract tests as a gate before any deployment to staging or production.
4. **Rotate test credentials** — Treat test service accounts like production credentials. Rotate on a schedule.
5. **OpenAPI-driven generation** — Use `schemathesis` to auto-generate and run tests directly from the OpenAPI spec.
6. **Monitor test run time** — Flag tests exceeding 10s for investigation. Slow tests hurt developer feedback loops.
7. **Separate test data per environment** — Dev, staging, and production must never share test accounts or test data.
8. **Tests are production code** — Apply the same code review, linting, and architectural standards to test code.
9. **Delete obsolete tests** — Removed endpoints must have their tests deleted, not commented out.
10. **Document test intent** — Use docstrings for non-obvious tests. Future maintainers should understand the "why".

---

## 10. Recommended Stack

```txt
# requirements.txt (pinned)
playwright==1.44.0          # HTTP client + browser automation
pytest==8.2.0               # Test runner
pydantic==2.7.0             # Schema validation
pydantic-settings==2.3.0    # Config management via env vars
pytest-xdist==3.5.0         # Parallel test execution
pytest-rerunfailures==14.0  # Flake retry handling
pytest-timeout==2.3.1       # Per-test timeout enforcement
allure-pytest==2.13.5       # Rich HTML reporting
faker==25.2.0               # Realistic test data generation
factory-boy==3.3.0          # Model/object factories
schemathesis==3.28.0        # OpenAPI-driven contract testing
python-dotenv==1.0.1        # .env file loading
```

### Install all dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

---

## Quick Reference: Test Execution Commands

```bash
# Run smoke tests only (fast, every commit)
pytest -m smoke -v

# Run full regression suite in parallel
pytest -m regression -n auto

# Run contract tests only
pytest -m contract -v

# Run security tests only
pytest -m security -v

# Run all tests with Allure reporting
pytest --alluredir=reports/

# Run with retry on flakes
pytest --reruns 2 --reruns-delay 1

# Run schemathesis against OpenAPI spec
schemathesis run https://api.example.com/openapi.json --checks all
```

---

*Last updated: 2026-03-17*