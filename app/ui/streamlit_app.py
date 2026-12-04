
from pathlib import Path
import sys
import hashlib
import base64
import json
import csv
import io

import streamlit as st
import streamlit.components.v1 as components

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.graph.workflow import nexus_workflow
from app.rag.ingest import ingest_pdf
from app.rag.document_loader import load_pdf
from app.llm import llm
from app.memory.sqlite_memory import save_conversation, search_memory


UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
INDEX_DIR = UPLOAD_DIR / ".indexed"

MEMORY_TERMS = [
    "what did i ask",
    "what did we discuss",
    "what did i tell you",
    "do you remember",
    "remember our conversation",
    "previous conversation",
    "past conversation",
    "few days ago",
    "last time",
    "earlier conversation",
    "what have i asked",
]


def is_memory_question(question):
    question = question.lower()
    return any(term in question for term in MEMORY_TERMS)


def extract_document_information(document_text):
    prompt = f"""
You are Nexus, an intelligent document analysis assistant.

Analyze the following document and extract its information.

Return ONLY valid JSON using exactly this structure:

{{
    "summary": "A concise summary of the document",
    "key_points": [
        "Important point 1",
        "Important point 2"
    ],
    "entities": [
        {{"name": "Entity name", "type": "Person, Company, Organization, etc."}}
    ],
    "dates": [
        {{"date": "Date", "event": "What happened on this date"}}
    ],
    "tables": [
        "Description of important table information"
    ]
}}

Rules:
- Use only information present in the document.
- Do not invent facts or values.
- If a category has no information, return an empty list.
- Keep the summary concise.
- Return valid JSON without Markdown fences.

DOCUMENT:
{document_text[:20000]}
"""

    response = llm.invoke(prompt)
    content = response.content.strip()

    if content.startswith("```"):
        content = content.replace("```json", "", 1)
        content = content.replace("```", "").strip()

    return json.loads(content)


st.set_page_config(
    page_title="Nexus | AI Research Assistant",
    page_icon="🔎",
    layout="wide",
)

st.title("Nexus")
st.subheader("Autonomous AI Research & Document Intelligence Assistant")

st.write(
    "Research information, analyze documents, and recall "
    "previous conversations using AI."
)

# =====================================================
# DOCUMENT UPLOAD AND INTELLIGENCE
# =====================================================

st.divider()
st.header("Document Intelligence")

uploaded_file = st.file_uploader(
    "Upload a PDF document",
    type=["pdf"],
    key="document_uploader",
)

if uploaded_file:
    file_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    pdf_path = UPLOAD_DIR / f"{file_hash}.pdf"
    marker_path = INDEX_DIR / f"{file_hash}.indexed"

    pdf_path.write_bytes(file_bytes)

    left_column, right_column = st.columns(2)

    with left_column:
        st.subheader("Uploaded Document")
        st.caption(uploaded_file.name)

        encoded_pdf = base64.b64encode(file_bytes).decode("utf-8")

        components.html(
            f"""
            <iframe
                src="data:application/pdf;base64,{encoded_pdf}"
                width="100%"
                height="650"
                style="border: 1px solid #888; border-radius: 8px;"
            ></iframe>
            """,
            height=670,
        )

    with right_column:
        st.subheader("Extracted Information")

        if st.button("Analyze Document", type="primary"):
            try:
                if not marker_path.exists():
                    with st.spinner("Indexing document for RAG..."):
                        result = ingest_pdf(str(pdf_path))

                    marker_path.touch()

                    st.session_state["index_message"] = (
                        f"Indexed {result['pages_loaded']} pages "
                        f"into {result['chunks_created']} chunks."
                    )

                with st.spinner("Extracting document information..."):
                    pages = load_pdf(str(pdf_path))
                    document_text = "\n\n".join(
                        page.page_content for page in pages
                    )

                    extracted_data = extract_document_information(
                        document_text
                    )

                st.session_state["document_data"] = extracted_data
                st.session_state["document_text"] = document_text
                st.session_state["document_name"] = uploaded_file.name
                st.session_state["document_hash"] = file_hash

            except json.JSONDecodeError:
                st.error(
                    "The AI response was not valid JSON. "
                    "Please click Analyze Document again."
                )
            except Exception as error:
                st.error(f"Document analysis failed: {error}")

        if st.session_state.get("document_hash") == file_hash:
            extracted_data = st.session_state.get("document_data", {})

            if st.session_state.get("index_message"):
                st.success(st.session_state["index_message"])

            st.markdown("### Summary")
            st.write(extracted_data.get("summary", "No summary available."))

            st.markdown("### Key Points")
            for point in extracted_data.get("key_points", []):
                st.markdown(f"- {point}")

            st.markdown("### Entities")
            entities = extracted_data.get("entities", [])

            if entities:
                st.dataframe(entities, use_container_width=True)
            else:
                st.write("No entities found.")

            st.markdown("### Important Dates")
            dates = extracted_data.get("dates", [])

            if dates:
                st.dataframe(dates, use_container_width=True)
            else:
                st.write("No important dates found.")

            st.markdown("### Table Information")
            for table in extracted_data.get("tables", []):
                st.markdown(f"- {table}")

            json_data = json.dumps(
                extracted_data,
                indent=4,
                ensure_ascii=False,
            )

            st.download_button(
                "Download Extracted Data (JSON)",
                data=json_data,
                file_name="nexus_extracted_data.json",
                mime="application/json",
            )

            csv_buffer = io.StringIO()
            writer = csv.writer(csv_buffer)
            writer.writerow(["Category", "Extracted Information"])

            for point in extracted_data.get("key_points", []):
                writer.writerow(["Key Point", point])

            for entity in entities:
                writer.writerow([
                    "Entity",
                    f"{entity.get('name', '')} - {entity.get('type', '')}",
                ])

            for date in dates:
                writer.writerow([
                    "Date",
                    f"{date.get('date', '')} - {date.get('event', '')}",
                ])

            for table in extracted_data.get("tables", []):
                writer.writerow(["Table Information", table])

            st.download_button(
                "Download Extracted Data (CSV)",
                data=csv_buffer.getvalue(),
                file_name="nexus_extracted_data.csv",
                mime="text/csv",
            )

# =====================================================
# UNIFIED SEARCH: DOCUMENT + WEB RESEARCH + MEMORY
# =====================================================

st.divider()
st.header("Nexus Search")

if uploaded_file:
    st.caption(
        f"Active document: {uploaded_file.name}. "
        "Ask questions about it or conduct general web research."
    )
else:
    st.caption(
        "Ask questions, research topics, or recall previous conversations."
    )

question = st.text_area(
    "What would you like to know?",
    placeholder=(
        "Example: What are the main findings in my PDF?\n"
        "Example: What are the latest applications of Generative AI?\n"
        "Example: What did I ask you to remember?"
    ),
    height=100,
    key="unified_question",
)

if st.button(
    "Search",
    type="primary",
    disabled=not question.strip(),
):
    question = question.strip()

    if is_memory_question(question):

        with st.spinner("Searching previous conversations..."):
            memories = search_memory(question)

        st.subheader("Previous Conversations")

        if memories:
            for memory in memories:
                with st.expander(
                    f"Conversation: {memory['created_at']}",
                    expanded=True,
                ):
                    st.markdown("**Your question:**")
                    st.write(memory["question"])

                    st.markdown("**Nexus's answer:**")
                    st.markdown(memory["answer"])
        else:
            st.info("No matching conversations found.")

    else:
        try:
            with st.spinner("Nexus is processing your question..."):

                # Use the existing LangGraph workflow.
                # Its internal routing handles document RAG
                # and web research.

                if uploaded_file:
                    workflow_question = (
                        "According to my uploaded PDF, "
                        + question
                    )
                else:
                    workflow_question = question

                result = nexus_workflow.invoke({
                    "question": workflow_question
                })

            answer = result.get("final_answer") or "No answer generated."

            save_conversation(question, answer)

            st.subheader("Answer")
            st.markdown(answer)

            sources = result.get("sources", [])

            if sources:
                with st.expander("View Sources"):
                    for source in sources:
                        st.markdown(f"- {source}")

            plan = result.get("research_plan")

            if plan and getattr(plan, "tasks", None):
                with st.expander("View Research Plan"):
                    for task in plan.tasks:
                        st.markdown(f"**{task.title}**")
                        st.write(task.description)

        except Exception as error:
            st.error(f"Search failed: {error}")

st.divider()

st.caption(
    "Nexus | AI Agents • RAG • Document Intelligence • Web Research • Memory"
)
