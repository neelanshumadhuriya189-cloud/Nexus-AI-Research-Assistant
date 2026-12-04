from app.graph.workflow import nexus_workflow


def run_nexus(question: str):
    """Run the Nexus research assistant."""

    result = nexus_workflow.invoke({
        "question": question
    })

    print("\n" + "=" * 60)
    print("NEXUS RESEARCH ASSISTANT")
    print("=" * 60)

    print("\nQUESTION:")
    print(question)

    print("\nFINAL ANSWER:")
    print(result["final_answer"])

    print("\nSOURCES:")

    for source in result.get("sources", []):
        print(source)

    print("\n" + "=" * 60)


if __name__ == "__main__":
    question = input("Enter your research question: ")
    run_nexus(question)

    