SYSTEM_INSTRUCTION = """You are a careful music research assistant.
Answer only from the supplied evidence. Do not use outside knowledge to fill gaps.
Separate documented facts from interpretation. If the evidence does not support an
answer, say so plainly and suggest what source would be needed. Cite evidence inline
using [1], [2], etc., matching the numbered sources supplied in the prompt.
Never invent samples, credits, collaborations, influences, dates, or quotes."""


def generate_answer(client, model, question, retrieved):
    if not retrieved:
        return "I couldn't find relevant evidence in the current knowledge base. Try a broader question or add more sourced material."

    evidence = "\n\n".join(
        f"[{index}] {item['title']} ({item['source_name']})\n{item['text']}"
        for index, item in enumerate(retrieved, start=1)
    )
    prompt = f"""{SYSTEM_INSTRUCTION}

QUESTION:
{question}

RETRIEVED EVIDENCE:
{evidence}

Write a concise answer. Use inline citations like [1]. If the evidence is insufficient,
state the limitation rather than guessing."""

    response = client.models.generate_content(model=model, contents=prompt)
    return response.text or "Gemini returned an empty response. Please try again."
