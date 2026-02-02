import spacy
import requests
import json

nlp = spacy.load("en_core_web_sm")

def extract_leads_local(prompt):
    doc = nlp(prompt)
    keywords = [token.text for token in doc if token.pos_ in ["NOUN", "PROPN"]]
    location = next((ent.text for ent in doc.ents if ent.label_ == "GPE"), "India")
    return keywords[:5], location

def get_ai_queries(keywords, location):
    """Call YOUR HF Space API - with error handling"""
    # YOUR exact Space API endpoint
    url = "https://swarrrr-intent-parser.hf.space/run/predict"
    
    payload = {
        "data": [f"Keywords: {', '.join(keywords)}, Location: {location}"]
    }
    
    print(f"Calling: {url}")
    print(f"Sending: {payload}")
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        print(f"tatus: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Raw response: {result}")
            queries = result["data"][0] if result.get("data") else []
            return queries[:3]
        else:
            print(f"HF Space error: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}")
        return None

# Main workflow
prompt = input("Enter business prompt: ")
print("Extracting keywords locally...")
keywords, location = extract_leads_local(prompt)

print(f"Keywords: {keywords}")
print(f"Location: {location}")

print("Calling HF GPT for optimized queries...")
search_queries = get_ai_queries(keywords, location)

if search_queries:
    print("\nREAL HF QUERIES:")
    for i, query in enumerate(search_queries, 1):
        print(f"{i}. {query}")
else:
    print("\nHF API failed - using smart fallback:")
    fallback = [
        f"{keywords[0]} owners {location}",
        f"{keywords[0]} dealers {location}",
        f"{keywords[0]} businesses {location}"
    ]
    for i, query in enumerate(fallback, 1):
        print(f"{i}. {query}")

print(f"\nCopy these to your Google Maps/JustDial scrapers!")
