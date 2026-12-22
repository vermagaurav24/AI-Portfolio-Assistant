
def get_profile(portfolio):
    return portfolio.profile.model_dump()


def get_skills(portfolio):
    return {
        "skills": portfolio.skills
    }


def get_projects(portfolio):
    return {
        "projects": [
            project.model_dump()
            for project in portfolio.projects
        ]
    }


def get_experience(portfolio):
    return {
        "experience": [
            experience.model_dump()
            for experience in portfolio.experience
        ]
    }


# Available tools registry
AVAILABLE_TOOLS = {
    "get_profile": get_profile,
    "get_skills": get_skills,
    "get_projects": get_projects,
    "get_experience": get_experience
}


def execute_tool(tool_name, portfolio):

    tool_function = AVAILABLE_TOOLS.get(tool_name)

    if tool_function is None:
        raise ValueError(
            f"Unknown tool: {tool_name}"
        )

    return tool_function(portfolio)
