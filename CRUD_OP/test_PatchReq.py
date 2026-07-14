import pytest
from playwright.sync_api import sync_playwright
from faker import Faker


faker = Faker()

@pytest.mark.order(5)
@pytest.mark.dependency(name="test_PatchReq.py::test_patchReq", depends=["test_listResponse.py::test_listResponse"], scope="session")
def test_patchReq(playwright:sync_playwright):
    payload={
                # "email": faker.email() ,
                # "firstName": faker.first_name(),
                "lastName": faker.last_name()
            }
    context=playwright.request.new_context()
    response=context.patch("http://localhost:8080/api/users/11",ignore_https_errors=True,
                         data=payload,
                         headers={"Content-Type":"application/json"})

    print(response)

    print("Status:", response.status)
    print("Headers:", response.headers)
    print("Body:", response.text())


    assert response.status in (200, 201,202,204,304)
    # ✅ GET request to verify update
    get_response = context.get("http://localhost:8080/api/users/11")
    user=get_response.json()["lastName"]
    print(get_response.json()["lastName"])

    # ✅ Read lastName from dictionary and assert

    assert user == payload["lastName"]


