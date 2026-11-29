from prompt_template import PromptTemplate


# Basic Prompt
basic_template = PromptTemplate(
    """
Create a travel plan.

Destination: {destination}
Duration: {duration} days
Budget: ${budget}
Travel Style: {travelStyle}
User Request: {request}
"""
)


# Engineered Prompt
travel_template = (
    PromptTemplate(
        """
Create a personalized travel itinerary.

User Request: {request}
"""
    )
    .with_context(
        """
Destination: {destination}
Duration: {duration} days
Budget: ${budget}
Travel Style: {travelStyle}
"""
    )
    .with_role("a professional travel planner")
    .with_constraints([
        "Create a travel plan for exactly {duration} days.",
        "Stay within the budget of ${budget} if feasible.",
        "Consider the user's travel preferences.",
        "Recommend restaurants and tourist attractions.",
        "Avoid unrealistic travel schedules.",
        "Clearly state budget assumptions.",
        "Do not invent confirmed prices or opening hours."
    ])
    .with_output_format(
        """
1. Trip Overview
2. Day-by-Day Itinerary
   - Morning
   - Afternoon
   - Evening
3. Recommended Restaurants
4. Estimated Budget Breakdown
5. Additional Travel Tips
"""
    )
)