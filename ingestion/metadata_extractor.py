import re

def detect_company(pages):
    text = "\n".join(page["text"] for page in pages)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    patterns = [
        r"Name of the Company\s*[:\-]\s*(.+)",
        r"Company Name\s*[:\-]\s*(.+)",
        r"Registered Name\s*[:\-]\s*(.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            candidate = match.group(1).strip()
            candidate = re.split(r"\s{2,}|\|", candidate)[0].strip()

            if len(candidate) <= 150:
                return candidate

    company_suffixes = [
        "limited",
        "ltd",
        "inc",
        "corporation",
        "corp",
        "plc",
        "llp",
        "private limited",
        "pvt ltd",
    ]

    excluded_keywords = [
        "annual report",
        "financial statements",
        "statement of",
        "board of directors",
        "economic zones act",
        "rules made thereunder",
        "government of india",
        "ministry of",
        "contents",
        "index",
        "balance sheet",
        "profit and loss",
    ]

    for line in lines[:100]:
        candidate = re.sub(r"\s*\|\s*\d+\s*$", "", line).strip()
        candidate = re.sub(r"\s+", " ", candidate)

        if not 3 <= len(candidate) <= 150:
            continue

        if any(keyword in candidate.lower() for keyword in excluded_keywords):
            continue

        if any(suffix in candidate.lower() for suffix in company_suffixes):
            if re.search(r"[A-Za-z]", candidate):
                return candidate

    return None
    
def detect_financial_year(pages):
    text = "\n".join(
        page["text"] for page in pages
    )

    patterns = [
        r"Current Financial Year\s*[:\-]?\s*(?:FY)?\s*(\d{4})",
        r"Financial Year\s*[:\-]?\s*(?:FY)?\s*(\d{4})",
        r"Year ended\s+(?:31 March|March 31,?)\s*(\d{4})",
        r"For the year ended\s+(?:31 March|March 31,?)\s*(\d{4})",
        r"FY\s?(\d{4})"
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            year = match.group(1)

            if year.isdigit():
                return f"FY{year}"

            return year.upper().replace(" ", "")

    return None
