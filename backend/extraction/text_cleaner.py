import re
import unicodedata

def clean_text(text):
    if not text:
        return ""
    text = unicodedata.normalize('NFKC', text)
    text = re.sub(r'\s+', ' ', text)
    text = "".join(ch for ch in text if unicodedata.category(ch)[0] != 'C')
    return text.strip()
