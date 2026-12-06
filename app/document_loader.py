from dataclasses import dataclass
from pathlib import Path
import re

@dataclass
class PolicyChunk:
    doc_id: str
    section: str
    heading: str
    text: str

def load_policy_chunks(policy_dir: Path) -> list[PolicyChunk]:
    """Load Markdown policies and preserve top-level numbered sections."""
    chunks: list[PolicyChunk] = []
    for path in sorted(policy_dir.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        doc_id = path.stem
        matches = list(re.finditer(r"(?m)^##\s+(\d+)\.\s+(.+?)\s*$", content))
        for i, match in enumerate(matches):
            start = match.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
            section_text = content[start:end].strip()
            # Keep the exact source wording for quote validation.
            chunks.append(PolicyChunk(
                doc_id=doc_id,
                section=match.group(1),
                heading=match.group(2).strip(),
                text=section_text
            ))
    return chunks
