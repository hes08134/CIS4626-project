
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal

from backend.prompts import (
    basic_template,
    travel_template,
    refinement_template
)
from backend.llm import generate_response
from backend.workflow import generate_multi_step_plan


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)


class TravelRequest(BaseModel):

    destination: str = Field(min_length=1)
    duration: int = Field(gt=0)
    budget: float = Field(ge=0)
    travelStyle: str
    request: str

    method: Literal[
        "basic", "engineered", "multi_step"
    ] = "engineered"


@app.get("/")
def home():
    return {"message": "Travel Planner API is running"}


@app.post("/generate")
def generate_plan(data: TravelRequest):

    try:

        start_time = time.perf_counter()

        user_data = data.model_dump(exclude={"method"})

        # Method A: Basic Prompt
        if data.method == "basic":

            prompt = basic_template.full_prompt(**user_data)
            result = generate_response(prompt)

        # Method B: Engineered Prompt
        elif data.method == "engineered":

            prompt = travel_template.full_prompt(**user_data)
            result = generate_response(prompt)

        # Method C: LangChain Multi-Step Workflow
        else:

            output = generate_multi_step_plan(user_data)
            result = output["result"]

        response_time = time.perf_counter() - start_time

        return {
            "result": result,
            "method": data.method,
            "response_time": round(response_time, 2)
        }

    except Exception as error:

        print("Error:", error)

        raise HTTPException(
            status_code=502,
            detail="Failed to generate travel plan."
        )

# Iterative Refinement Request
class RefinementRequest(BaseModel):
    destination: str = Field(min_length=1)
    duration: int = Field(gt=0)
    budget: float = Field(ge=0)
    travelStyle: str
    request: str

    previous_plan: str = Field(min_length=1)
    refinement_request: str = Field(min_length=1)


# Iterative Refinement Endpoint
@app.post("/refine")
def refine_plan(data: RefinementRequest):

    try:
        start_time = time.perf_counter()

        prompt = refinement_template.full_prompt(
            **data.model_dump()
        )

        result = generate_response(prompt)

        response_time = time.perf_counter() - start_time

        return {
            "result": result,
            "method": "refinement",
            "response_time": round(response_time, 2)
        }

    except Exception as error:

        print("Refinement Error:", error)

        raise HTTPException(
            status_code=502,
            detail="Failed to refine travel plan."
        )