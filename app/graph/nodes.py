
import re

from app.graph.state import NexusState
from app.agents.planner import create_research_plan
from app.tools.search import search_web
from app.rag.retriever import retrieve_documents
from app.llm import llm


DOCUMENT_ONLY_TERMS = [
    "according to my uploaded pdf",
    "according to the uploaded pdf",
    "according to my pdf",
    "from my pdf",
    "in my uploaded document",
    "according to my document",
]


def is_document_only_question(question: str) -> bool:
    question = question.lower()
    return any(term in question for term in DOCUMENT_ONLY_TERMS)


def planner_node(state: NexusState):
    plan = create_research_plan(state["question"])

    return {
        "research_plan": plan,
        "research_results": [],
        "retrieved_documents": [],
        "sources": [],
    }


def research_node(state: NexusState):
    question = state["question"]

    if is_document_only_question(question):
        return {"research_results": []}

    plan = state["research_plan"]
    research_results = []

    if plan:
        for task in plan.tasks:
            results = search_web(
                task.description,
                max_results=3,
            )

            research_results.append({
                "task": task.title,
                "description": task.description,
                "results": results,
            })

    return {"research_results": research_results}


def rag_node(state: NexusState):
    documents = retrieve_documents(
        state["question"],
        k=4,
    )

    return {"retrieved_documents": documents}


def answer_node(state: NexusState):

    question = state["question"]
    pdf_requested = is_document_only_question(question)

    final_sections = []
    used_sources = []

    # PDF-specific questions: use only uploaded PDF evidence.
    if pdf_requested:

        documents = state.get("retrieved_documents", [])
        pdf_context = []
        pdf_sources = []

        for index, document in enumerate(documents, start=1):
            source_id = f"D{index}"

            source_name = document.metadata.get(
                "source", "Unknown document"
            )

            page_number = document.metadata.get(
                "page", "Unknown"
            )

            pdf_context.append(
                f"""
SOURCE ID: [{source_id}]
DOCUMENT: {source_name}
PAGE: {page_number}
EVIDENCE:
{document.page_content}
"""
            )

            pdf_sources.append({
                "id": source_id,
                "text": (
                    f"[{source_id}] {source_name}, "
                    f"page {page_number}"
                ),
            })

        if not pdf_context:
            return {
                "final_answer": (
                    "I could not find relevant information "
                    "in your uploaded PDF."
                ),
                "sources": [],
            }

        prompt = f"""
You are Nexus, an evidence-based research assistant.

QUESTION:
{question}

PDF EVIDENCE:
{"".join(pdf_context)}

STRICT RULES:
- Use only the supplied PDF evidence.
- Do not use general knowledge or web information.
- Do not invent examples, numbers, or explanations.
- Every factual claim must have an exact PDF source citation.
- Use only the source IDs supplied above.
- If information is missing, say so.
- Answer in simple language.
- Keep the answer under 250 words.
- Do not add unrelated topics.

Write the answer now.
"""

        response = llm.invoke(prompt)
        answer = response.content.strip()

        valid_ids = {
            source["id"] for source in pdf_sources
        }

        cited_ids = set(
            re.findall(r"\[(D\d+)\]", answer)
        )

        if not cited_ids or not cited_ids.issubset(valid_ids):
            answer = (
                "I could not generate a properly cited answer "
                "from the available PDF evidence."
            )
            cited_ids = set()

        used_sources = [
            source["text"]
            for source in pdf_sources
            if source["id"] in cited_ids
        ]

        return {
            "final_answer": answer,
            "sources": used_sources,
        }

    # Normal research: process each web research topic separately.
    research_results = state.get("research_results", [])
    web_source_number = 1

    for research_item in research_results:

        task_title = research_item.get(
            "task", "Research topic"
        )

        task_description = research_item.get(
            "description", ""
        )

        task_context = []
        task_sources = []

        for result in research_item.get("results", []):

            title = result.get("title", "Untitled source")
            url = result.get("url", "")
            content = result.get("content", "")

            if not content.strip():
                continue

            source_id = f"W{web_source_number}"
            web_source_number += 1

            task_context.append(
                f"""
SOURCE ID: [{source_id}]
TITLE: {title}
URL: {url}
EVIDENCE:
{content[:1500]}
"""
            )

            task_sources.append({
                "id": source_id,
                "text": f"[{source_id}] {title}: {url}",
            })

        # Do not generate an answer without evidence.
        if not task_context:
            final_sections.append(
                f"### {task_title}\n"
                "Insufficient evidence found for this topic."
            )
            continue

        prompt = f"""
You are Nexus, an evidence-based research assistant.

USER QUESTION:
{question}

YOUR RESEARCH TOPIC:
{task_title}

SEARCH QUERY:
{task_description}

EVIDENCE FOR THIS TOPIC ONLY:
{"".join(task_context)}

STRICT RULES:
- Answer only about this research topic.
- Use only the evidence provided above.
- Do not use general knowledge to fill missing information.
- Do not borrow facts from other industries or topics.
- Do not invent statistics, percentages, dates, or company examples.
- Include a statistic only if its exact value is explicitly present
  in the supplied evidence.
- Every factual claim must have an exact source citation.
- Use only the source IDs supplied above.
- If the evidence is insufficient, say so clearly.
- Focus on applications relevant to the user's question.
- Do not add unrelated challenges or limitations.
- Use simple language and concise bullet points.
- Keep this section under 120 words.

Write only this research topic's answer.
"""

        response = llm.invoke(prompt)
        section_answer = response.content.strip()

        valid_ids = {
            source["id"] for source in task_sources
        }

        cited_ids = set(
            re.findall(r"\[(W\d+)\]", section_answer)
        )

        # Reject answers with missing or invalid citations.
        if not cited_ids or not cited_ids.issubset(valid_ids):
            section_answer = (
                "Insufficient evidence found to produce "
                "a properly cited answer for this topic."
            )
            cited_ids = set()

        final_sections.append(
            f"### {task_title}\n{section_answer}"
        )

        for source in task_sources:
            if source["id"] in cited_ids:
                used_sources.append(source["text"])

    if not final_sections:
        return {
            "final_answer": (
                "No usable research evidence was found."
            ),
            "sources": [],
        }

    final_answer = "\n\n".join(final_sections)

    return {
        "final_answer": final_answer,
        "sources": used_sources,
    }
