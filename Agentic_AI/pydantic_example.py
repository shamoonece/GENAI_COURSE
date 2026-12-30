import asyncio, time
from pydantic import BaseModel, ValidationError
from typing import Optional

# class User(BaseModel):
#     name: str
#     age: int


# class Product(BaseModel):
#     name: str
#     price: float
#     in_stock: bool = True
#     discount: Optional[float] = None

# print("Model created")

# try:
#     user = User(name="Shamoon", age="Forty One")
# except ValidationError as e:
#     print("Pydantic caught the problem")
#     print(e)

# print("Name:", user.name)
# print("Age:",user.age + 2)


# product_01 = Product(name="Car", price=450.50)
# print(product_01)
# print("Product Name:", product_01.name)
# print("Product availability:", product_01.in_stock)
# print("Product Discount:", product_01.discount)

# class Address(BaseModel):
#     city: str
#     pincode:str

# class Person(BaseModel):
#     name: str
#     address: Address

# person = Person(name="Shamoon", address={"city":"Bangalore", "pincode":"560043"})

# print(person)
# print(person.address.city)
# print(person.address.pincode)

# async def Welcome():
#     print("Assalamu Alaikum")
#     await asyncio.sleep(1)
#     print("Ahlan Wa Sahlan")

# if __name__ == "__main__":
#     asyncio.run(Welcome())


#Synchronous execution:
# def cook_one_stove(dish, seconds):
#     print("Start cooking:", dish)
#     time.sleep(seconds)
#     print("Cooking finished:", dish)

 
# Start = time.time()

# cook_one_stove("Rice",5)
# cook_one_stove("Sambar",3)

# print(f"Total time taken {round(time.time() - Start,1)}s")

#async execution
print("async Execution")
async def cook(dish, seconds):
    print(f"Start cooking: {dish}")
    await asyncio.sleep(seconds)
    print(f"Done Cooking: {dish} ")
    return dish

async def main():
    start = time.time()
    await asyncio.gather(
        cook("Rice",5),
        cook("Vegetables",3)
    )

    print(f"Total time taken {round(time.time() - start, 1)}s")

asyncio.run(main())