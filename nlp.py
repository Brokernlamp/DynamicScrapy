import spacy

nlp = spacy.load("en_core_web_sm")

def extract_leads(doc):
    intent = "lead_generation"  # Default; customize via rule-based matcher
    keywords = [token.text for token in doc if token.pos_ in ["NOUN", "PROPN"]]
    entities = [(ent.text, ent.label_) for ent in doc.ents]
    search_params = {
        "intent": intent,
        "keywords": keywords[:5],  # Limit for scrapers
        "location": next((e[0] for e in entities if e[1] == "GPE"), "India")
    }
    return search_params

prompt = input("Enter your prompt: ")
doc = nlp(prompt)
params = extract_leads(doc)
print(params)  
