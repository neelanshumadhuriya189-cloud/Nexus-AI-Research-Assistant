from typing import TypedDict, Optional, List, Any

from app.schemas import ResearchPlan


class NexusState(TypedDict):
    question: str
    research_plan: Optional[ResearchPlan]
    research_results: List[dict]
    retrieved_documents: List[Any]
    final_answer: Optional[str]
    sources: List[str]
    