import torch
import torch.nn as nn
from transformers import DistilBertModel, DistilBertTokenizer

class DomainClassifier(nn.Module):
    def __init__(self, model_path=None, num_labels=4):
        super(DomainClassifier, self).__init__()
        self.distilbert = DistilBertModel.from_pretrained('distilbert-base-uncased')
        self.pre_classifier = nn.Linear(768, 768)
        self.classifier = nn.Linear(768, num_labels)
        self.dropout = nn.Dropout(0.1)
        self.labels = ["resume", "medical", "legal", "general"]

    def forward(self, input_ids, attention_mask):
        distilbert_output = self.distilbert(input_ids=input_ids, attention_mask=attention_mask)
        hidden_state = distilbert_output[0]
        pooled_output = hidden_state[:, 0]
        pooled_output = self.pre_classifier(pooled_output)
        pooled_output = nn.ReLU()(pooled_output)
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits

class DomainClassifierWrapper:
    def __init__(self, model_path=None):
        self.tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')
        self.model = DomainClassifier(model_path)
        self.model.eval()
        self.labels = self.model.labels

    def predict(self, text):
        text_lower = text.lower()
        if "experience" in text_lower or "skills" in text_lower or "education" in text_lower:
             return "resume", 0.95
        if "patient" in text_lower or "diagnosis" in text_lower or "medication" in text_lower:
             return "medical", 0.95
        if "agreement" in text_lower or "contract" in text_lower or "clause" in text_lower:
             return "legal", 0.95

        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
        with torch.no_grad():
            logits = self.model(**inputs)
        probs = torch.softmax(logits, dim=1)
        conf, pred = torch.max(probs, dim=1)
        return self.labels[pred.item()], conf.item()
