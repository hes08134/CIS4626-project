
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.prompts import travel_template
from backend.llm import generate_response

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


# User travel profile
class TravelRequest(BaseModel):
    destination: str = Field(min_length=1)
    duration: int = Field(gt=0)
    budget: float = Field(ge=0)
    travelStyle: str
    request: str


@app.get("/")
def home():
    return {"message": "Travel Planner API is running"}


@app.post("/generate")
def generate_plan(data: TravelRequest):

    try:
        # Step 1: Construct the prompt
        prompt = travel_template.full_prompt(
            destination=data.destination,
            duration=data.duration,
            budget=data.budget,
            travelStyle=data.travelStyle,
            request=data.request
        )

        # Step 2: Generate a travel plan using Gemini
        result = generate_response(prompt)

        # Step 3: Return the generated travel plan
        return {"result": result}

    except Exception as error:
        print("Error:", error)

        raise HTTPException(
            status_code=502,
            detail="Failed to generate travel plan."
        )
