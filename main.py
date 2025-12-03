from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel
import pandas as pd

from processing import (
    preprocess_data,
    compute_mean_visit_time,
    compute_patterns,
    compute_conditional_probabilities,
    get_conditional_probabilities
)

from validation import validate_customer_id

app = FastAPI()

API_KEY = "Pepe"

processed_prob_df = None   # <---- store results in memory


def require_api_key(api_key: str = Header(None)):
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API Key")
    return True


@app.get("/process")
def process_file(api_key: str = Header(None),Request:request):
    global processed_prob_df
    if api_key != API_KEY:

        request=request.

        df = preprocess_data(df)

        customer_patterns = compute_conditional_probabilities(df)

        processed_prob_df = get_conditional_probabilities(customer_patterns, df)
    else:
        raise HTTPException(status_code=401, detail="Invalid or missing API Key")
    return {
        "message": "Processing completed",
        "rows_processed": len(df),
        "unique_customers": df['CustomerID'].nunique(),
        "probability_records": len(processed_prob_df),
    }


class CustomerRequest(BaseModel):
    customer_id: str
    timestamp: str


@app.post("/customer")
def get_customer_probability(payload: CustomerRequest):
    global processed_prob_df

    if processed_prob_df is None:
        raise HTTPException(status_code=400, detail="Run /process first")

    customer_id = payload.customer_id

    valid, msg = validate_customer_id(customer_id)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)

    df = processed_prob_df

    if customer_id not in df["CustomerID"].astype(str).unique():
        raise HTTPException(status_code=404, detail="Customer ID not found")

    cust_df = df[df["CustomerID"].astype(str) == customer_id]

    records = cust_df.to_dict(orient="records")

    for r in records:
        r["RequestTimestamp"] = payload.timestamp

    return {
        "customer_id": customer_id,
        "records_found": len(records),
        "data": records
    }
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", reload=True)
