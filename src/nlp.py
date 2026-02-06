import spacy
import re

class NLPProcessor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback or instructions to download
            # In a real app, we might download here, but for now we'll just set it to None
            print("Spacy model 'en_core_web_sm' not found. Some NLP features might be limited.")
            self.nlp = None

    def extract_entities(self, text):
        """Extracts simple entities using Spacy if available."""
        if not self.nlp:
            return {"ORG": [], "DATE": [], "PERSON": [], "GPE": []}
        
        doc = self.nlp(text[:100000]) # Limit length for performance
        entities = {"ORG": [], "DATE": [], "PERSON": [], "GPE": [], "MONEY": []}
        
        for ent in doc.ents:
            if ent.label_ in entities:
                if ent.text not in entities[ent.label_]:
                    entities[ent.label_].append(ent.text)
                    
        return entities

    def extract_clauses_regex(self, text):
        """
        Splits text into potential clauses using regex patterns commonly found in contracts.
        This is a heuristic approach.
        """
        # Pattern to find headers like "1. Definitions", "Article II", "Section 3.1"
        # We look for a newline, followed by a number or Roman numeral, followed by text.
        pattern = r"\n(?:\d+\.|[IVX]+\.|[A-Z]\.)\s+[A-Za-z\s]+"
        
        clauses = []
        splits = re.split(pattern, text)
        headers = re.findall(pattern, text)
        
        # Combine header with content
        # This is a rough approximation
        if splits and len(splits) > 0:
            # The first chunk might be the preamble
            clauses.append({"title": "Preamble/Intro", "content": splits[0].strip()})
            
            for i, header in enumerate(headers):
                if i + 1 < len(splits):
                    clauses.append({
                        "title": header.strip(), 
                        "content": splits[i+1].strip()
                    })
        
        return clauses

def get_processor():
    return NLPProcessor()
