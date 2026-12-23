from datetime import date
from typing import Annotated, Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field, StringConstraints

from src.agent import run_agent
from src.memory import Memory
from src.predict import RISK_THRESHOLD, predict_one
from src.text import classify_ticket

app = FastAPI(title="Swiggy Care Copilot")


sessions = {}


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]



class Order(BaseModel):
    order_id: str = "ORD000000"
    customer_id: str = Field(pattern=r"^C\d{4}$")
    order_date: date
    order_hour: int = Field(ge=0, le=23)
    city: str
    city_tier: Literal["Metro", "Tier-2"]
    cuisine_category: Literal["North Indian", "South Indian", "Biryani", "Fast Food", "Desserts", "Chinese"]
    membership_level: Literal["Basic", "Silver", "Gold"]
    payment_mode: Literal["UPI", "Card", "Cash on Delivery", "Wallet"]
    weather: Literal["Clear", "Rain"]
    items_count: int = Field(ge=1)
    order_value_inr: float = Field(gt=0)
    delivery_distance_km: float = Field(gt=0, le=15)
    promised_eta_min: int = Field(gt=0)
    actual_delivery_min: int = Field(gt=0)
    restaurant_rating: float = Field(ge=0, le=5)
    customer_age: float = Field(ge=0, le=120)
    customer_tenure_days: int = Field(ge=0)
    orders_last_90d: int = Field(ge=0)
    avg_order_value_inr: float = Field(gt=0)
    is_high_value_order: bool


class Ticket(BaseModel):
    text: Text


class Question(BaseModel):
    message: Text
    session_id: Text


@app.get("/health")
def health():
    return {"status": "ok", "model_version": "v2"}


@app.post("/predict-risk")
def predict_risk(order: Order):
    risk = predict_one(order.model_dump())
    return {"refund_risk": round(risk, 4), "threshold": RISK_THRESHOLD, "high_risk": risk >= RISK_THRESHOLD}


@app.post("/triage")
def triage(ticket: Ticket):
    category, confidence = classify_ticket(ticket.text)
    return {"category": category, "confidence": round(confidence, 4)}


@app.post("/ask")
def ask(question: Question):
    memory = sessions.setdefault(question.session_id, Memory())
    result = run_agent(question.message, memory)
    return {"answer": result["answer"], "trace": result["trace"]}
