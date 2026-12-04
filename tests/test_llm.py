from app.llm import llm


def test_llm_connection():
    response = llm.invoke("Say exactly: Nexus is working")

    assert response.content
    assert isinstance(response.content, str)
    