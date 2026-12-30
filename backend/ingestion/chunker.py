
def chunk_text(
    text: str,
    chunk_size: int = 900,
    overlap: int = 150
) -> list[str]:
    """
    Split text into overlapping chunks.

    chunk_size and overlap are measured in characters.
    """

    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    text = " ".join(text.split())

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            # Prefer a sentence boundary.
            sentence_end = max(
                text.rfind(". ", start, end),
                text.rfind("? ", start, end),
                text.rfind("! ", start, end)
            )

            if sentence_end > start + chunk_size // 2:
                end = sentence_end + 1
            else:
                # Otherwise prefer a word boundary.
                word_end = text.rfind(" ", start, end)

                if word_end > start:
                    end = word_end

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks
