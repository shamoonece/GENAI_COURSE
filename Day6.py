profile = {"name" : "Shamoon", "age" : 41, "City" : "Bangalore"}

# print(profile)
# print(profile['City'])
# profile['Marital_Status'] = 'Single'
# print(profile)
# profile['age'] = 42
# print(profile)

profile2 = {'Marital_Status': 'Married', 'Skill': 'AI', 'City':'Chennai'}
merged = profile | profile2
print(merged)