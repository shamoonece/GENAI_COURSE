def Add(a,b):
    return a+b


def Subtract(a, b):
    return a-b

def Divide(a, b):
    if b > a:
        return "Error: Division by a larger number"
    else:
        return a/b


def Multiply(a,b):
    return a*b


calcInput = input("Welcome to Shamoon Calculator! Enter A for addition, S for Subtraction, D for Division, M for Multiplication: ")
x = input("Enter value 1: ")
y = input("Enter value 2: ")
if calcInput.upper() == "A":
    print(Add(int(x),int(y)))
elif calcInput.upper() == "S":
    print(Subtract(int(x),int(y)))
elif calcInput.upper() == "D":
    print(Divide(int(x),int(y)))
elif calcInput.upper() == "M":
    print(Multiply(int(x),int(y)))
else:
    print('Invalid Input! Please enter A, S, D or M ')