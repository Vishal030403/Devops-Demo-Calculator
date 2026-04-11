from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import ast
import math
from typing import Any
import uvicorn

app = FastAPI(title="Scientific Calculator API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExpressionRequest(BaseModel):
    expression: str


ALLOWED_FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "log": math.log,      # log(x) or log(x, base)
    "log10": math.log10,
    "exp": math.exp,
    "pow": math.pow,
    "factorial": math.factorial,
    "ceil": math.ceil,
    "floor": math.floor,
    "abs": abs,
    "round": round,
}

ALLOWED_CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}


def safe_eval(expr: str) -> Any:
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise HTTPException(status_code=400, detail="Invalid expression syntax")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)

        if isinstance(node, ast.Constant):  # Python 3.8+
            if isinstance(node.value, (int, float)):
                return node.value
            raise HTTPException(status_code=400, detail="Only numeric constants are allowed")

        if isinstance(node, ast.BinOp):
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.FloorDiv):
                return left // right
            if isinstance(node.op, ast.Mod):
                return left % right
            if isinstance(node.op, ast.Pow):
                return left ** right
            raise HTTPException(status_code=400, detail="Unsupported operator")

        if isinstance(node, ast.UnaryOp):
            operand = _eval(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            if isinstance(node.op, ast.USub):
                return -operand
            raise HTTPException(status_code=400, detail="Unsupported unary operator")

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise HTTPException(status_code=400, detail="Invalid function call")
            func_name = node.func.id
            if func_name not in ALLOWED_FUNCTIONS:
                raise HTTPException(status_code=400, detail=f"Function '{func_name}' is not allowed")
            args = [_eval(arg) for arg in node.args]
            try:
                return ALLOWED_FUNCTIONS[func_name](*args)
            except Exception as exc:
                raise HTTPException(status_code=400, detail=f"Function error: {exc}")

        if isinstance(node, ast.Name):
            if node.id in ALLOWED_CONSTANTS:
                return ALLOWED_CONSTANTS[node.id]
            raise HTTPException(status_code=400, detail=f"Unknown identifier '{node.id}'")

        raise HTTPException(status_code=400, detail="Unsupported expression")

    try:
        return _eval(tree)
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Division by zero")


@app.get("/")
def read_root():
    return {
        "message": "Scientific Calculator API",
        "usage": "POST /calculate with {'expression': 'sin(pi/2) + sqrt(16)'}",
    }


@app.post("/calculate")
def calculate(payload: ExpressionRequest):
    result = safe_eval(payload.expression)
    return {"expression": payload.expression, "result": result}


if __name__ == "__main__":

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)