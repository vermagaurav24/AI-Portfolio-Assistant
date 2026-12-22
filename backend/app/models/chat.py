from pydantic import BaseModel, Field
from typing import List, Literal


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    user_id: str = Field(min_length=1)
    history: List[ChatMessage] = Field(default_factory=list)


class AIResponse(BaseModel):
    answer: str
    suggested_questions: List[str] = Field(
        default_factory=list
    )

    category: Literal[
        "profile",
        "skills",
        "projects",
        "experience",
        "education",
        "general"
    ]

    found_in_portfolio: bool


class QuestionAnalysis(BaseModel):

    intent: Literal[
        "profile",
        "skills",
        "projects",
        "experience",
        "education",
        "general"
    ]

    search_keywords: List[str] = Field(
        default_factory=list
    )

    search_category: Literal[
        "profile",
        "skills",
        "projects",
        "experience",
        "education",
        "general"
    ]


class ChatResponse(AIResponse):

    history: List[ChatMessage] = Field(
        default_factory=list
    )
