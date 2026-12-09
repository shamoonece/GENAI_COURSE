#conditinal statements
score = int(input("Enter your score: "))
if score > 100:
    print("Invalid score")
elif score >= 90 and score <= 100:
    print("Grade: A+")
elif score >= 80:
    print("Grade: A")
elif score >= 70:
    print("Grade: B")
else:
    print("Fail")

#Nested conditional statements

#ternary operator
status = "Intelligent" if score >= 95 else "Not Intelligent"
print(status)