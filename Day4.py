#For Loop : Passing Dictionary
# dict = {"name":"John", "age": 30, "City":"Chennai", "Marital_Status": "Single"}

# for key in dict:
#     print(f"Key: {key}")

# for value in dict.values():
#     print(f"Value: {value}")

# for key, value in dict.items():
#     print(key, ":", value)


#For Loop: Passing 2 list and converting them into dictionary
listKey = ["name", "age", "City", "Marital_Status"]
listValue = ["John", 30, "Chennai", "Single"]

result = {}
for i in listKey:
    for j in listValue:
        result[i] = j

print(result)
for key in result:
    print(f"key: {key}")