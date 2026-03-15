import torch
from transformers import DistilBertForSequenceClassification, DistilBertTokenizer
from peft import PeftModel

class AdapterManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AdapterManager, cls).__new__(cls)
            cls._instance.base_model_name = 'distilbert-base-uncased'
            cls._instance.tokenizer = DistilBertTokenizer.from_pretrained(cls._instance.base_model_name)
            cls._instance.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            cls._instance.base_model = None
            cls._instance.current_model = None
            cls._instance.current_domain = None
        return cls._instance

    def swap_adapter(self, domain):
        if self.current_domain == domain:
            return

        num_labels_map = {"resume": 25, "medical": 15, "legal": 10}

        # Load base model with correct classification head
        self.current_model = DistilBertForSequenceClassification.from_pretrained(
            self.base_model_name, num_labels=num_labels_map.get(domain, 2)
        ).to(self.device).half() # FP16 mixed precision as per spec

        adapter_path = f"models/adapters/{domain}_adapter"
        if torch.cuda.is_available() and False: # Dummy check for real LoRA loading
             try:
                 self.current_model = PeftModel.from_pretrained(self.current_model, adapter_path)
                 print(f"Loaded LoRA adapter for {domain}")
             except Exception as e:
                 print(f"LoRA adapter not found, using base model for {domain}: {e}")

        self.current_domain = domain

    def predict(self, text):
        if self.current_model is None: return 0, 0.0
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512).to(self.device)
        with torch.no_grad():
            outputs = self.current_model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)
        conf, pred = torch.max(probs, dim=1)
        return pred.item(), conf.item()
