from faker import Faker
import random


faker=Faker()
flist={
"fname":faker.first_name(),
"lname":faker.last_name(),
"email":faker.email(),
"ssn":faker.ssn(),
"address":faker.address(),
"city":faker.city(),
"state":faker.state(),
"country":faker.country(),
"time":faker.date_time()
}


for key, value in flist.items():
    print("\n",key,"- ", value,end="")