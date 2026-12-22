
def retrieve_portfolio_context(portfolio, analysis):

    category = analysis.search_category

    # Convert Pydantic model into dictionary
    portfolio_data = portfolio.model_dump()

    # Retrieve information based on category
    if category == "profile":
        result = {
            "profile": portfolio_data.get("profile", {})
        }

    elif category == "skills":
        result = {
            "skills": portfolio_data.get("skills", [])
        }

    elif category == "projects":
        result = {
            "projects": portfolio_data.get("projects", [])
        }

    elif category == "experience":
        result = {
            "experience": portfolio_data.get("experience", [])
        }

    elif category == "education":
        result = {
            "education": portfolio_data.get("education", [])
        }

    else:
        result = {
            "profile": portfolio_data.get("profile", {})
        }

    return result
