from app.agents.planner import create_research_plan


def test_planner_creates_research_plan():
    question = "How is generative AI changing the healthcare industry?"

    plan = create_research_plan(question)

    assert plan.research_question == question
    assert len(plan.tasks) >= 3
    assert len(plan.tasks) <= 5

    for task in plan.tasks:
        assert task.title
        assert task.description
        assert task.expected_output