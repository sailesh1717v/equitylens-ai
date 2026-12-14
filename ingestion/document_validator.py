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