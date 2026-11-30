
from langchain_core.runnables import RunnableLambda

from backend.llm import generate_response
from backend.prompts import (
    analysis_template,
    recommendation_template,
    itinerary_template
)


# Step 1: Analyze user requirements
def analyze_requirements(data: dict) -> dict:

    print("Step 1: Analyzing requirements...")

    prompt = analysis_template.full_prompt(**data)
    analysis = generate_response(prompt)

    return {
        **data,
        "analysis": analysis
    }


# Step 2: Recommend travel activities
def recommend_activities(data: dict) -> dict:

    print("Step 2: Recommending activities...")

    prompt = recommendation_template.full_prompt(**data)
    recommendations = generate_response(prompt)

    return {
        **data,
        "recommendations": recommendations
    }


# Step 3: Generate final itinerary
def generate_itinerary(data: dict) -> dict:

    print("Step 3: Generating itinerary...")

    prompt = itinerary_template.full_prompt(**data)
    itinerary = generate_response(prompt)

    return {
        **data,
        "result": itinerary
    }


# LangChain Multi-Step Workflow
travel_workflow = (
    RunnableLambda(analyze_requirements)
    | RunnableLambda(recommend_activities)
    | RunnableLambda(generate_itinerary)
)


# Execute the workflow
def generate_multi_step_plan(data: dict) -> dict:

    return travel_workflow.invoke(data)
