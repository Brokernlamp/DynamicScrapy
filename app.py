import gradio as gr
import spacy
from transformers import pipeline

# Load models (HF cloud handles downloads)
@gr.cache
def load_models():
    nlp = spacy.load("en_core_web_sm")
    llm = pipeline("text-generation", model="distilgpt2")
    return nlp, llm

def extract_leads(doc):
    keywords = [token.text for token in doc if token.pos_ in ["NOUN", "PROPN"]]
    location = next((ent.text for ent in doc.ents if ent.label_ == "GPE"), "India")
    return keywords[:5], location

def orchestrate(prompt):
    if not prompt.strip():
        return "Please enter a business prompt!", "", []
    
    nlp, llm = load_models()
    doc = nlp(prompt)
    keywords, location = extract_leads(doc)
    
    gen_prompt = f"""Generate 3 optimized JustDial/Google Maps search queries for lead generation:
Keywords: {', '.join(keywords)}
Location: {location}

Queries:
1. """
    
    response = llm(gen_prompt, max_length=150, num_return_sequences=1)[0]['generated_text']
    queries = [q.strip() for q in response.split('\n')[:4] if q.strip('123. ') and len(q)>10]
    
    extracted = f"**Keywords**: {', '.join(keywords)}\n**Location**: {location}"
    return "✅ Processing complete!", extracted, queries

# Gradio Interface
with gr.Blocks(title="AI Lead Gen Orchestrator") as demo:
    gr.Markdown("# 🚀 AI Lead Generation Orchestrator")
    gr.Markdown("Enter business goal → Extract keywords → Generate optimized search queries")
    
    with gr.Row():
        prompt_input = gr.Textbox(
            label="Business Prompt", 
            placeholder="I want to sell gym software in Chennai",
            lines=2
        )
        generate_btn = gr.Button("Generate Search Parameters", variant="primary")
    
    extracted_output = gr.Markdown(label="Extracted Parameters")
    queries_output = gr.JSON(label="AI Search Queries", height=200)
    
    generate_btn.click(
        fn=orchestrate,
        inputs=prompt_input,
        outputs=[prompt_input, extracted_output, queries_output]
    )

if __name__ == "__main__":
    demo.launch()
