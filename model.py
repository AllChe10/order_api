from pydantic import BaseModel, Field
from typing import Literal
from decimal import Decimal

class Order(BaseModel):
    title: str
    price: Decimal = Field(gt=0)
    status: Literal["new", "paid", "cancelled"] = "new"
