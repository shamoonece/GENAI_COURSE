from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/calculate")
def calculate(operation: str, a: float, b: float):
    if operation == "add":
        result = a + b
    elif operation == "subtract":
        result = a - b
    elif operation == "multiply":
        result = a * b
    elif operation == "divide":
        if b == 0:
            raise HTTPException(status_code=400, detail="Cannot divide by zero")
        result = a / b
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported operation. Use add, subtract, multiply, or divide.",
        )

    return {"operation": operation, "a": a, "b": b, "result": result}