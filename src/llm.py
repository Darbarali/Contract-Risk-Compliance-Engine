import json
import os
import openai

class LLMEngine:
    def __init__(self, api_key=None, provider="openai"):
        self.api_key = api_key
        self.provider = provider
        
        if api_key:
            if provider == "openai":
                try:
                    from openai import OpenAI
                    self.client = OpenAI(api_key=api_key)
                except Exception as e:
                    print(f"Error init OpenAI: {e}")
                    self.client = None
            elif provider == "gemini":
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=api_key)
                    self.client = genai
                except Exception as e:
                    print(f"Error init Gemini: {e}")
                    self.client = None
        else:
            self.client = None

    def analyze_contract(self, contract_text, strict_mode=False):
        """
        Sends the contract text to the LLM for analysis.
        Returns a JSON object with risk assessment, summary, etc.
        """
        if not self.api_key:
            return self._get_mock_response()

        system_prompt = """
        You are an expert AI Legal Assistant for Indian SMEs. 
        Analyze the following contract text.
        Your output MUST be valid JSON with the following structure:
        {
            "contract_type": "string",
            "parties": ["string", "string"],
            "summary": "string",
            "overall_risk_score": integer (0-100),
            "risk_level": "Low" | "Medium" | "High",
            "clauses": [
                {
                    "title": "string",
                    "explanation": "string (simple business language)",
                    "risk_level": "Low" | "Medium" | "High",
                    "issue": "string (optional, if risky)",
                    "recommendation": "string (optional, if risky)"
                }
            ],
            "missing_clauses": ["string"],
            "compliance_check": {
                "jurisdiction_issues": "string",
                "indian_law_compliance": "string"
            }
        }
        Do not include markdown formatting (like ```json), just the raw JSON string.
        Focus on identifying risks related to: Penalty Clauses, Indemnity, Unilateral Termination, Arbitration, Auto-Renewal, Non-compete.
        If the input is in Hindi, translate the analysis to English.
        """

        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Contract Text (truncated if too long):\n{contract_text[:50000]}"}
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                return json.loads(response.choices[0].message.content)
            
            elif self.provider == "gemini":
                model = self.client.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(
                    f"{system_prompt}\n\nContract Text:\n{contract_text[:30000]}",
                    generation_config={"response_mime_type": "application/json"}
                )
                # Clean up any potential markdown backticks if the model ignores the mime type slightly (though flash is good at it)
                text_resp = response.text.strip()
                if text_resp.startswith("```json"):
                    text_resp = text_resp[7:-3]
                elif text_resp.startswith("```"):
                    text_resp = text_resp[3:-3]
                return json.loads(text_resp)
            
        except Exception as e:
            return {"error": str(e)}

    def _get_mock_response(self):
        """Returns a dummy analysis for demonstration purposes."""
        return {
            "contract_type": "Service Agreement (Mock Analysis)",
            "parties": ["Vendor Corp", "Client Ltd"],
            "summary": "This is a mock analysis because no API Key was provided. The contract outlines a service arrangement between Vendor Corp and Client Ltd.",
            "overall_risk_score": 65,
            "risk_level": "Medium",
            "clauses": [
                {
                    "title": "Termination",
                    "explanation": "Either party can terminate with 30 days notice.",
                    "risk_level": "Low",
                    "issue": "",
                    "recommendation": ""
                },
                {
                    "title": "Indemnification",
                    "explanation": "Client must indemnify Vendor for all losses regardless of fault.",
                    "risk_level": "High",
                    "issue": "Unfairly broad indemnification obligation on Client.",
                    "recommendation": "Limit indemnity to Client's negligence or willful misconduct."
                },
                {
                    "title": "Non-Compete",
                    "explanation": "Client cannot hire similar vendors for 2 years.",
                    "risk_level": "Medium",
                    "issue": "Restrictive period is quite long.",
                    "recommendation": "Negotiate down to 6-12 months."
                }
            ],
            "missing_clauses": ["Confidentiality", "Dispute Resolution"],
            "compliance_check": {
                "jurisdiction_issues": "Governing law is vague.",
                "indian_law_compliance": "Check applicability of Indian Contract Act 1872."
            }
        }

    def generate_template(self, template_type, details):
        """Generates a contract template."""
        if not self.api_key:
            return f"Mock Template for {template_type}:\n\n1. Definitions...\n2. Term...\n(Please provide API Key for real generation)"
        
        # logic to generate template via LLM
        return "Template generation implementation placeholder."

