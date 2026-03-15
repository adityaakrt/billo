import easyocr

class OCRExtractor:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(OCRExtractor, cls).__new__(cls)
            cls._instance.reader = easyocr.Reader(['en'], gpu=False)
        return cls._instance

    def extract(self, file_path):
        try:
            result = self.reader.readtext(file_path, detail=0)
            return " ".join(result)
        except Exception as e:
            print(f"Error extracting text from image {file_path}: {e}")
            return None

def extract_text_from_image(file_path):
    extractor = OCRExtractor()
    return extractor.extract(file_path)
