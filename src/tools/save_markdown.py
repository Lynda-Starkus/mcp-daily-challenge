
import os

def save_markdown(filename: str, content: str) -> str:
    if not filename or any(ch in filename for ch in '/\\'):
        raise ValueError("Invalid filename")
    os.makedirs("out", exist_ok=True)
    path = os.path.join("out", filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path
