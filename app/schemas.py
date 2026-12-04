from typing import List
from pydantic import BaseModel, Field


class ResearchTask(BaseModel):
    task_id: int = Field(description="Unique task number")
    title: str = Field(description="Short task title")
    description: str = Field(description="What needs to be done")
    expected_output: str = Field(description="Expected result of this task")


class ResearchPlan(BaseModel):
    research_question: str = Field(description="Original user question")
    tasks: List[ResearchTask] = Field(
        description="List of tasks required to answer the question"
    )
    