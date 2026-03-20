from fastapi import FastAPI, Response, Request, HTTPException, Header, Depends
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import uuid
import time
from itsdangerous import Signer, BadSignature
from datetime import datetime

app = FastAPI()

# ----------------------
# ЗАДАНИЕ 3.1 (ПОЛЬЗОВАТЕЛЬ)
# ----------------------

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int] = Field(None, gt=0)
    is_subscribed: Optional[bool] = False

@app.post("/create_user")
def create_user(user: UserCreate):
    return user


# ----------------------
# ЗАДАНИЕ 3.2 (ПРОДУКТЫ)
# ----------------------

sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99}
]

@app.get("/product/{product_id}")
def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    return {"error": "Product not found"}

@app.get("/products/search")
def search_products(keyword: str, category: str = None, limit: int = 10):
    results = []

    for product in sample_products:
        if keyword.lower() in product["name"].lower():
            if category:
                if product["category"] == category:
                    results.append(product)
            else:
                results.append(product)

    return results[:limit]


# ----------------------
# ЗАДАНИЕ 5.1–5.3 (АВТОРИЗАЦИЯ)
# ----------------------

SECRET_KEY = "secret123"
signer = Signer(SECRET_KEY)

@app.post("/login")
def login(response: Response):
    user_id = str(uuid.uuid4())
    timestamp = int(time.time())

    data = f"{user_id}.{timestamp}"
    signed = signer.sign(data).decode()

    response.set_cookie("session_token", signed, max_age=300, httponly=True)
    return {"message": "Logged in"}

@app.get("/profile")
def profile(request: Request, response: Response):
    token = request.cookies.get("session_token")

    if not token:
        raise HTTPException(status_code=401, detail="No session")

    try:
        data = signer.unsign(token).decode()
        user_id, timestamp = data.split(".")
        timestamp = int(timestamp)

        now = int(time.time())
        diff = now - timestamp

        if diff > 300:
            raise HTTPException(status_code=401, detail="Session expired")

        if 180 <= diff < 300:
            new_data = f"{user_id}.{now}"
            new_signed = signer.sign(new_data).decode()
            response.set_cookie("session_token", new_signed, max_age=300, httponly=True)

        return {"user_id": user_id}

    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session")


# ----------------------
# ЗАДАНИЕ 5.4–5.5 (ЗАГОЛОВКИ)
# ----------------------

class CommonHeaders(BaseModel):
    user_agent: str
    accept_language: str

@app.get("/headers")
def get_headers(user_agent: str = Header(...), accept_language: str = Header(...)):
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }

@app.get("/info")
def info(response: Response, headers: CommonHeaders = Depends()):
    response.headers["X-Server-Time"] = datetime.now().isoformat()

    return {
        "message": "Добро пожаловать!",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }