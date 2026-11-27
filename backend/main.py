
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Allow requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# User travel information
class TravelRequest(BaseModel):
    destination: str
    duration: int
    budget: float
    travelStyle: str
    request: str


# Test endpoint
@app.get("/")
def home():
    return {"message": "Travel Planner API is running"}


# Receive travel information from React
@app.post("/generate")
def generate_plan(data: TravelRequest):

    result = (
        f"Destination: {data.destination}\n"
        f"Duration: {data.duration} days\n"
        f"Budget: ${data.budget}\n"
        f"Travel Style: {data.travelStyle}\n"
        f"Request: {data.request}"
    )

    return {"result": result}
