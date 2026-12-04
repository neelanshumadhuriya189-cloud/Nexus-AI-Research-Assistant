from app.graph.workflow import nexus_workflow


def test_workflow():
    result = nexus_workflow.invoke({
        "question": "What are the latest applications of Generative AI?"
    })

    assert result["research_plan"] is not None
    assert len(result["research_results"]) > 0
    assert result["retrieved_documents"] is not None
    assert result["final_answer"] is not None
    assert len(result["final_answer"]) > 0
    assert "sources" in result
    