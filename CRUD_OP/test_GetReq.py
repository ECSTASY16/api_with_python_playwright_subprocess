
import pytest
from playwright.sync_api import sync_playwright
import faker
faker=faker.Faker()

@pytest.mark.order(1)
@pytest.mark.dependency(name="test_GetReq.py::test_getReq")
def test_getReq(playwright: sync_playwright):
   context= playwright.request.new_context(ignore_https_errors=True)
   response=context.get(url="https://dummyjson.com/users")


   for i in response.json()["users"]:
      print("")
      print(i["firstName"]+"|",i["lastName"]+"|",i["phone"]+"|",i["email"]+"|", i["ssn"])


def test_getname(playwright: sync_playwright):
   context=playwright.request.new_context(ignore_https_errors=True)
   response=context.get(url="https://dummyjson.com/users")

   for j in response.json()['users']:
      print("")
      print(j["firstName"])

payload={
   "email": faker.email(),
   "firstName": faker.first_name(),
   "lastName": faker.last_name()
}

def test_addname(playwright: sync_playwright):
    context=playwright.request.new_context(ignore_https_errors=True)
    response=context.post("http://localhost:8080/api/users",data=payload,headers={"Content-Type":"application/json"})


