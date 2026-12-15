
import re


def detect_company(pages):
    text = "\n".join(
        page["text"] for page in pages
    )

    # Check explicit company name labels first.
    patterns = [
        r"Company name\s*[:\-]\s*(.+)",
        r"Name of the Company\s*[:\-]\s*(.+)",
        r"Company\s*[:\-]\s*(.+)"
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            return match.group(1).strip()

    # Check document headers such as "Infosys Limited | 1".
    for line in text.splitlines()[:10]:
        candidate = line.strip()

        match = re.match(
            r"^([A-Z][A-Za-z&.,()' -]+?)\s*\|\s*\d+\s*$",
            candidate
        )

        if match:
            return match.group(1).strip()

    # Fallback: check uppercase company names.
    for line in text.splitlines()[:10]:
        candidate = line.strip()

        if (
            candidate.isupper()
            and 3 <= len(candidate) <= 100
            and re.search(r"[A-Z]", candidate)
            and not any(
                keyword in candidate
                for keyword in [
                    "ANNUAL REPORT",
                    "FINANCIAL YEAR",
                    "BOARD OF DIRECTORS",
                    "STATEMENT OF",
                ]
            )
        ):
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
