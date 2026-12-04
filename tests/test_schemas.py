from app.schemas import ResearchPlan, ResearchTask


def test_research_task_schema():
    task = ResearchTask(
        task_id=1,
        title="Market analysis",
        description="Research the current market",
        expected_output="Market trends report"
    )

    assert task.task_id == 1
    assert task.title == "Market analysis"


def test_research_plan_schema():
    plan = ResearchPlan(
        research_question="What are the latest AI trends?",
        tasks=[
            ResearchTask(
                task_id=1,
                title="Research trends",
                description="Find current AI trends",
                expected_output="List of AI trends"
            )
        ]
    )

    assert len(plan.tasks) == 1
    assert plan.research_question == "What are the latest AI trends?"
    