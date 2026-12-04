from app.llm import llm
from app.schemas import ResearchPlan


def create_research_plan(question: str) -> ResearchPlan:
    """Create focused research tasks that cover every part of a question."""

    structured_llm = llm.with_structured_output(ResearchPlan)

    prompt = f"""
You are an expert web research planner.

User's research question:
{question}

Create exactly 3 distinct research tasks.

Rules:
- Identify the main topics, categories, or aspects in the question.
- If the question names multiple domains, dedicate a separate task to each domain.
- Do not create three broad or repetitive searches.
- Each task must focus on one specific topic.
- Write the description as a clear, detailed web search query.
- Include the relevant domain in the query.
- Do not invent topics unrelated to the question.
- Every task must contain all required fields:
  task_id: integer
  title: short string
  description: string
  expected_output: string
- Use task_id values 1, 2, and 3.
- Do not leave any field empty.

Return only the structured research plan.
"""

    return structured_llm.invoke(prompt)