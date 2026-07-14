import pytest
from playwright.sync_api import sync_playwright


@pytest.mark.order(6)
@pytest.mark.dependency(name="test_DeleteReq.py::test_deleteReq", depends=["test_PatchReq.py::test_patchReq"], scope="session")
def test_deleteReq(playwright: sync_playwright):
    context= playwright.request.new_context()
    response=context.delete("http://localhost:8080/api/users/11")
    print(response)

@pytest.mark.order(7)
@pytest.mark.dependency(depends=["test_DeleteReq.py::test_deleteReq"], scope="session")
def test_getReq(playwright: sync_playwright):
        context = playwright.request.new_context()
        get_response=context.get("http://localhost:8080/api/users/11")
        print(get_response.status)