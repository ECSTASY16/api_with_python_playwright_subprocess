# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Activate virtual environment (Windows bash)
source .venv/Scripts/activate

# Run all tests (both suites)
pytest CRUD_OP/ Public_APIs/

# Run a single suite
pytest CRUD_OP/ -v
pytest Public_APIs/ -v

# Run a single test file
pytest Public_APIs/test_schema_validation.py -v

# Run a single test function
pytest Public_APIs/test_auth_and_headers.py::test_login_returns_token -v

# Run tests with Allure reporting
pytest Public_APIs/ --alluredir=allure_results/

# Generate and open Allure HTML report
allure generate allure_results/ -o allure-report/ --clean
allure open allure-report/

# Install Playwright browsers (required on fresh setup)
playwright install
```

## Architecture

This is an API testing project using **Playwright's sync API** (not `requests`) as the HTTP client, with **pytest** as the test runner and **Faker** for test data generation.

### Key Design Patterns

- Tests use `sync_playwright()` context manager directly — each test creates its own `APIRequestContext` without shared fixtures or a base client class.
- Local tests target `http://localhost:8080/api/users` (requires a running local server).
- External tests target public APIs: `https://dummyjson.com`, `https://simple-grocery-store-api.click/products`, and `https://jsonplaceholder.typicode.com`.
- `reqres.in` was dropped — it sits behind Cloudflare which blocks Playwright's non-browser HTTP client with a 403.
- No `conftest.py`, `pytest.ini`, or `requirements.txt` exist — configuration is implicit and dependencies are managed directly in the `.venv/`.

### Test Files (`CRUD_OP/`)

| File | HTTP Method | Target |
|------|-------------|--------|
| `Test_PostReq.py` | POST + GET | localhost:8080 |
| `test_GetReq.py` | GET | dummyjson.com |
| `test_DeleteReq.py` | DELETE + GET | localhost:8080 |
| `test_PatchReq.py` | PATCH | localhost:8080 |
| `test_listResponse.py` | GET (list) | simple-grocery-store-api.click |

### Test Files (`Public_APIs/`) — concept-focused, no local server needed

| File | Concept | API |
|------|---------|-----|
| `test_crud_jsonplaceholder.py` | Full CRUD lifecycle | jsonplaceholder.typicode.com |
| `test_schema_validation.py` | Field/type validation | jsonplaceholder.typicode.com |
| `test_pagination.py` | Pagination & query params | dummyjson.com |
| `test_request_chaining.py` | Multi-step request chains | jsonplaceholder.typicode.com |
| `test_negative_testing.py` | 404 / 400 / error handling | both |
| `test_auth_and_headers.py` | Login, tokens, headers | dummyjson.com |

### Stack Versions

- Python 3.13.6, pytest 9.0.2, playwright 1.58.0, faker 40.11.0, allure-pytest 2.15.3
