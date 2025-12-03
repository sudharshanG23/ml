def validate_customer_id(customer_id: str):

    if not isinstance(customer_id, str):
        return False, "Customer ID must be a string"

    if customer_id == "0":
        return False, "Invalid customer ID: cannot be 0"

    if len(customer_id) < 5:
        return False, "Customer ID is out of range (min length = 5)"

    return True, "Valid"


from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()


class CustomerRequest(BaseModel):
    CustomerID: str
    VisitingHour: int
    Day: int
    Probability: float
    Timestamp: datetime


@app.post("/customer", response_model=CustomerRequest)
async def create_customer(request: CustomerRequest):
    return request
