from generation.llm_client import generate_response
from generation.context_builder import build_context
from generation.prompt_builder import SYSTEM_PROMPT,build_user_prompt
from generation.citation_manager import extract_sources,format_sources

def generate_answer(question, retrieved_documents):
    """
    Generate an evidence-based answer using retrieved
    financial documents and the Groq LLM.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")
    if not retrieved_documents:
        return (
            "Insufficient evidence: No relevant financial "
            "documents were retrieved."
        )

    context = build_context(retrieved_documents)

    if not context:
        return (
            "Insufficient evidence: Retrieved documents "
            "contain no usable text."
        )

    user_prompt = build_user_prompt(
        question,
        context
    )

    answer = generate_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt
    )

    if not answer or not answer.strip():
        raise RuntimeError("The LLM returned an empty response.")

    if answer.strip().startswith("INSUFFICIENT_EVIDENCE"):
        clean_answer = answer.strip().replace(
            "INSUFFICIENT_EVIDENCE", "", 1
        ).strip()

        return (
            f"{clean_answer}\n\n"
            "Sources:\n"
            "No direct supporting sources available."
        )

    sources = extract_sources(retrieved_documents,question=question,answer=answer)

    if not sources:
        return (
            "Insufficient evidence: No verifiable source "
            "references were found."
        )

    formatted_sources = format_sources(sources)

    final_answer = (
        f"{answer.strip()}\n\n"
        f"Sources:\n{formatted_sources}"
    )

    return final_answer
