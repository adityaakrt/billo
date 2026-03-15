import spacy
import re
from spacy.matcher import Matcher

class NERExtractor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            import os
            os.system("python -m spacy download en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
        self.matcher = Matcher(self.nlp.vocab)
        self._setup_custom_rules()

    def _setup_custom_rules(self):
        skills = ["Python", "React", "Node.js", "SQL", "Machine Learning", "Docker"]
        for skill in skills:
            self.matcher.add("SKILL", [[{"LOWER": skill.lower()}]])

    def extract(self, text, domain):
        doc = self.nlp(text)
        entities = []
        for ent in doc.ents:
            entities.append({"text": ent.text, "label": ent.label_})
        matches = self.matcher(doc)
        for match_id, start, end in matches:
            string_id = self.nlp.vocab.strings[match_id]
            entities.append({"text": doc[start:end].text, "label": string_id})
        if domain == "resume":
            email = re.search(r'[\w\.-]+@[\w\.-]+', text)
            if email: entities.append({"text": email.group(), "label": "EMAIL"})
            phone = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
            if phone: entities.append({"text": phone.group(), "label": "PHONE"})
        return entities

    def structure_results(self, text, domain, entities):
        if domain == "resume":
            return {
                "name": next((e["text"] for e in entities if e["label"] == "PERSON"), None),
                "email": next((e["text"] for e in entities if e["label"] == "EMAIL"), None),
                "phone": next((e["text"] for e in entities if e["label"] == "PHONE"), None),
                "skills": list(set(e["text"] for e in entities if e["label"] == "SKILL")),
                "education": [e["text"] for e in entities if e["label"] in ["ORG", "GPE"] and ("University" in e["text"] or "College" in e["text"])]
            }
        return {}
