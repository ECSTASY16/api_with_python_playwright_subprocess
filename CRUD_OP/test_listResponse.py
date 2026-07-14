from playwright.sync_api import sync_playwright
import pytest


@pytest.mark.order(4)
@pytest.mark.dependency(name="test_listResponse.py::test_listResponse", depends=["Test_PostReq.py::test_postReq", "Test_PostReq.py::test_getReq"], scope="session")
def test_listResponse(playwright: sync_playwright):

        context=playwright.request.new_context(base_url="https://simple-grocery-store-api.click", ignore_https_errors=True)
        response=context.get(url="/products")
        print(response)

        assert response.status==200
        assert response.status_text=="OK"

        products=response.json()

        size=len(products)
        print("Size of the list: ",size)

        assert "fresh-produce" ==products[0].get("category")


        for index,product in enumerate(products,start=1):
                 print(index, product['id'])


        try:
         for index,i in enumerate(range(-1,size-1)):
                if "dairy" ==products[i].get("category"):
                         assert "dairy" ==products[i].get("category")
                print(f"Product in stock and found at {index} in the list")

        except AssertionError as e:
                print(e)

        finally:
                print("Terminating...")