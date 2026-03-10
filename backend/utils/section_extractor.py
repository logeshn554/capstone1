import re


def extract_section_3_2(text: str) -> str:
    """Extract content from Section 3.2 of the PDF.
    
    The entire section3-2.pdf is Section 3.2 content, so we return it as-is.
    """
    normalized = text.replace("\r\n", "\n").strip()
    
    if not normalized:
        print("[WARN] PDF text is empty")
        return ""
    
    # Since the entire PDF is Section 3.2, just return it all
    print(f"[OK] Using entire PDF as Section 3.2 content: {len(normalized)} chars")
    return normalized
