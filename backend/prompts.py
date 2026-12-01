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


# Step 1: Requirement Analysis
analysis_template = (
    PromptTemplate("""
    Analyze the following travel requirements.

    Destination: {destination}
    Duration: {duration} days
    Budget: ${budget}
    Travel Style: {travelStyle}
    User Request: {request}
    """)
    .with_role("a professional travel requirement analyst")
    .with_constraints([
        "Identify the user's main travel goals.",
        "Identify budget and time constraints.",
        "Consider personal preferences and special requests.",
        "Identify potential travel difficulties.",
        "Clearly state any necessary assumptions."
    ])
    .with_output_format("""
        1. Travel Goals
        2. User Preferences
        3. Budget and Time Constraints
        4. Special Requirements
        5. Potential Challenges
    """)
)


# Step 2: Activity Recommendation
recommendation_template = (
    PromptTemplate("""
    Recommend suitable travel activities based on the
    following user information and requirement analysis.

    Destination: {destination}
    Duration: {duration} days
    Budget: ${budget}
    Travel Style: {travelStyle}
    User Request: {request}

    Requirement Analysis:
    {analysis}
    """)
    .with_role("a local travel recommendation expert")
    .with_constraints([
        "Recommend activities that match user preferences.",
        "Recommend tourist attractions and restaurants.",
        "Consider travel distance and transportation.",
        "Consider the user's budget and available time.",
        "Avoid inventing confirmed prices or opening hours."
    ])
    .with_output_format("""
        1. Recommended Attractions
        2. Recommended Restaurants
        3. Transportation Options
        4. Estimated Activity Costs
        5. Alternative Activities
    """)
)


# Step 3: Itinerary Generation
itinerary_template = (
    PromptTemplate("""
    Create a personalized travel itinerary using the
    requirement analysis and activity recommendations.

    Destination: {destination}
    Duration: {duration} days
    Budget: ${budget}
    Travel Style: {travelStyle}
    User Request: {request}

    Requirement Analysis:
    {analysis}

    Activity Recommendations:
    {recommendations}
    """)
    .with_role("a professional travel planner")
    .with_constraints([
        "Create an itinerary for exactly {duration} days.",
        "Stay within the budget of ${budget} if feasible.",
        "Reflect the user's preferences and requirements.",
        "Organize activities into a realistic travel schedule.",
        "Provide an estimated budget breakdown.",
        "Clearly state whether lodging is included.",
        "Do not present unverified information as confirmed."
    ])
    .with_output_format("""
        1. Trip Overview
        2. Day-by-Day Itinerary
        - Morning
        - Afternoon
        - Evening
        3. Recommended Restaurants
        4. Estimated Budget Breakdown
        5. Additional Travel Tips
    """)
)

# Iterative Refinement
refinement_template = (
    PromptTemplate("""
    Revise the existing travel itinerary based on
    the user's additional request.

    Original Travel Profile:
    Destination: {destination}
    Duration: {duration} days
    Budget: ${budget}
    Travel Style: {travelStyle}
    Original Request: {request}

    Current Travel Plan:
    {previous_plan}

    Additional User Request:
    {refinement_request}
    """)
    .with_role("a professional travel planner")
    .with_constraints([
        "Modify the existing itinerary based on the additional request.",
        "Preserve previous activities and preferences unless changes are necessary.",
        "Respect the latest user request when it conflicts with earlier preferences.",
        "Consider budget, duration, and travel distance.",
        "Update the estimated budget breakdown.",
        "Clearly state whether lodging is included.",
        "Explain the major changes made to the itinerary.",
        "Do not present unverified information as confirmed.",
        "Return the complete revised itinerary, not just the changes."
    ])
    .with_output_format("""
        1. Summary of Changes
        2. Updated Trip Overview
        3. Revised Day-by-Day Itinerary
        - Morning
        - Afternoon
        - Evening
        4. Recommended Restaurants
        5. Updated Estimated Budget Breakdown
        6. Additional Travel Tips
    """)
)