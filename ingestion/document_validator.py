from pathlib import Path

def detect_file_type(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        return{
            "status": "rejected",
            "reason": "File does not exist."
        }
    
    with open(file_path,"rb") as file:
        file_signature = file.read(8)

    if file_signature.startswith(b"%PDF-"):
        return{
            "status": "accepted",
            "file_type": "pdf",
            "reason": "PDF file is detected."
        }

    if file_signature.startswith(b"\x89PNG\r\n\x1a\n"):
        return {
            "status": "accepted",
            "file_type": "image",
            "format": "png",
            "reason": "PNG image detected."
        }

    if file_signature.startswith(b"\xff\xd8\xff"):
        return{
            "status": "accepted",
            "file_type": "image",
            "format": "jpeg",
            "reason": "JPEG image detected."
        }

    return{
        "status": "rejected",
        "reason": "Unsupported file format."
    }


def validate_financial_content(pages):
    """
    Check whether extracted document text contains
    sufficient evidence of financial or business reporting.
    """

    if not pages:
        return {
            "status": "rejected",
            "reason": "No readable document content found."
        }

    text = " ".join(
        page.get("text", "") for page in pages).lower()

    if not text.strip():
        return {
            "status": "rejected",
            "reason": "Document contains no readable text."
        }

    indicator_groups = {
        "financial_statements": [
            "balance sheet",
            "income statement",
            "cash flow",
            "financial statements",
            "ratio analysis",
        ],
        "financial_metrics": [
            "revenue",
            "net profit",
            "operating profit",
            "earnings per share",
            "eps",
            "profit before tax",
            "profit after tax",
            "ebitda",
            "debt",
            "return on equity",
            "roe",
            "roce",
        ],
        "business_reporting": [
            "annual report",
            "quarterly results",
            "financial results",
            "investor presentation",
            "financial year",
            "management discussion",
            "management commentary",
            "financial performance",
        ],
    }

    matched_groups = []

    for group, keywords in indicator_groups.items():
        if any(keyword in text for keyword in keywords):
            matched_groups.append(group)

    if len(matched_groups) < 2:
        return {
            "status": "rejected",
            "reason": "Document does not contain sufficient financial reporting indicators."
        }

    return {
        "status": "accepted",
        "reason": "Financial document content detected.",
        "matched_groups": matched_groups
    }
