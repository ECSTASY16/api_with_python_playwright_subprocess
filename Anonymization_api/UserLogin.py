import playwright
from playwright.sync_api import sync_playwright
import pytest
import json
from pathlib import Path

#https://stgtr-ocrjmtapi.sureprep.com/api/User/update-user --For Stage
#https://qat-ocrjmtapi.sureprep.com/api/User/update-user --For QAT

@pytest.fixture(scope="module")
def login_credentials():
    """Load login credentials from JSON file"""
    json_file = Path(__file__).parent / "login.json"
    with open(json_file, 'r') as f:
        data = json.load(f)
    return data


@pytest.fixture(scope="module")
def user_update_data():
    """Load user update data from JSON file"""
    json_file = Path(__file__).parent / "userrole.json"

    with open(json_file, 'r') as f:
        data = json.load(f)
    return data


@pytest.fixture(scope="module")
def login_response(playwright: sync_playwright, login_credentials):
    """Login and return full response object"""
    context = playwright.request.new_context()
    print(f"Logging in with: {login_credentials['userName']}")

    response = context.post("https://devtr-ocrjmtapi.sureprep.com/api/Authentication/Login",
                          data=login_credentials,
                          headers={"Content-Type": "application/json"}
                          )

    print(f"Login response status: {response.status}")
    return response


@pytest.fixture(scope="module")
def auth_token(login_response):
    """Extract authentication token from login response"""
    token = login_response.json().get("token")
    print(f"Token obtained: {token}")
    return token


@pytest.mark.order(1)
def test_userlogin(login_response, auth_token):
    """Verify login returns status 200 and a valid token"""
    # Check response status
    assert login_response.status == 200, f"Login failed with status {login_response.status}"
    print(f"Login response status: {login_response.status}")

    # Check response body
    response_data = login_response.json()
    print(f"Login response body: {response_data}")

    # Verify token
    assert auth_token is not None, "Token is None"
    assert len(auth_token) > 0, "Token is empty"
    print(f"Login successful, token: {auth_token}")


@pytest.mark.order(2)
def test_update_user_role(playwright: sync_playwright, auth_token, user_update_data):
    """Update user role using authenticated token and data from JSON file"""
    context = playwright.request.new_context()

    print(f"Loading data from JSON: {user_update_data}")

    response = context.post("https://devtr-ocrjmtapi.sureprep.com/api/User/update-user",
                           data=user_update_data,
                           headers={"Content-Type": "application/json",
                                    "Authorization": f"Bearer {auth_token}"})

    print(f"Response status: {response.status}")
    print(f"Response body: {response.text()}")
    print("Role Updated on dev")
    assert response.ok, f"Update failed with status {response.status}"



