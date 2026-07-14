import pytest
from playwright.sync_api import sync_playwright
from faker import Faker
import random

# Creating new resource
fake=Faker()
payload={  "email": fake.email(),
  "firstName": fake.first_name(),
  "lastName": fake.last_name()
   }

@pytest.mark.order(2)
@pytest.mark.dependency(name="Test_PostReq.py::test_postReq", depends=["test_GetReq.py::test_getReq"], scope="session")
def test_postReq(playwright: sync_playwright):


   context= playwright.request.new_context()
   response=context.post("http://localhost:8080/api/users",
   data=payload,
   headers={"Content-Type": "application/json"})

   print(f"Status code: {response.status}")

   assert response.status == 201, f"unexpected status code: {response.status}"

   print(f"response body: {response.text()}")




# verifying the record is created with get method
@pytest.mark.order(3)
@pytest.mark.dependency(name="Test_PostReq.py::test_getReq")
def test_getReq(playwright: sync_playwright):
   context= playwright.request.new_context()
   response1=context.get("http://localhost:8080/api/users")

   jasondata=response1.json()

   assert "pranay" in jasondata.get["firstName"]
   for k,d in enumerate(jasondata):

      print(k,d["firstName"],d["lastName"])

   # count = 0
   # for i in range(len(jasondata)):
   #      if "TRONE"==jasondata[i].get("firstName"):
   #          count += 1
   #          print(f"TRONE name is present at index {i}")
   # print(f"Total occurrences of TRONE: {count}")

                 # assert "TRONE"==jasondata[i].get("firstName")
                 # break



