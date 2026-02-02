import requests
import json
import re
from typing import List, Dict

class AWSLeadGenPipeline:
    def __init__(self):
        self.aws_url = "http://13.51.44.36:3000"
        self.model = "llama3"
    
    def nlp_extract_keywords(self, user_input: str) -> Dict:
        """Step 1: Extract business + location from user input"""
        patterns = {
            'business': r'(gym|restaurant|salon|shop|clinic|hotel|software|service)',
            'location': r'(chennai|tambaram|velachery|mumbai|delhi|bangalore)'
        }
        
        keywords = {'business': '', 'location': 'chennai', 'leads_needed': 50}
        
        # Simple NLP - extract keywords
        for key, pattern in patterns.items():
            matches = re.findall(pattern, user_input.lower())
            if matches:
                keywords[key] = matches[0]
        
        return keywords
    
    def aws_model_optimize(self, keywords: Dict) -> List[str]:
        """Step 2: Send to AWS model for query optimization"""
        prompt = f"""
        User wants {keywords['leads_needed']} leads for {keywords['business']} in {keywords['location']}.
        
        Generate 5 SPECIFIC JustDial/Google Maps search queries. Format exactly:
        1. "exact search phrase" | expected leads: X
        
        Must be real, scrapeable queries with phone number potential.
        """
        
        resp = requests.post(f"{self.aws_url}/api/generate", json={
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"num_predict": 200, "temperature": 0.1}
        }, timeout=45)
        
        return self.parse_queries(resp.json()["response"])
    
    def parse_queries(self, response: str) -> List[str]:
        """Step 3: Parse model output → clean queries"""
        queries = []
        lines = response.split('\n')
        for line in lines:
            if line.strip().startswith(('1.', '2.', '3.', '4.', '5.')):
                query = re.search(r'"([^"]+)"', line)
                if query:
                    queries.append(query.group(1))
        return queries[:5]
    
    def run_pipeline(self, user_input: str) -> Dict:
        """🎯 FULL PIPELINE EXECUTION"""
        print(f"💬 User: {user_input}")
        
        # Step 1: NLP
        keywords = self.nlp_extract_keywords(user_input)
        print(f"🔍 Keywords: {keywords}")
        
        # Step 2: AWS Model
        queries = self.aws_model_optimize(keywords)
        print("📞 OPTIMIZED QUERIES:")
        for i, query in enumerate(queries, 1):
            print(f"  {i}. {query}")
        
        return {
            "keywords": keywords,
            "queries": queries,
            "ready_for_scraping": True
        }

# 🏃‍♂️ PRODUCTION USAGE
if __name__ == "__main__":
    pipeline = AWSLeadGenPipeline()
    
    while True:
        user_input = input("\n💼 Business (quit=exit): ")
        if user_input.lower() in ['quit', 'exit']:
            break
        
        result = pipeline.run_pipeline(user_input)
        print(f"\n✅ PIPELINE COMPLETE: {len(result['queries'])} queries ready!")
