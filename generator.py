import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
client = None
if gemini_api_key and gemini_api_key != "your_gemini_api_key_here":
    client = genai.Client(api_key=gemini_api_key)

def generate_complaint(data, matched_ipc):
    if not client:
        return "Error: Gemini API key is missing or not configured correctly in .env file."
        
    ipc_str = ""
    for ipc in matched_ipc:
        ipc_str += f"- {ipc.get('section', '')}: {ipc.get('title', '')} - {ipc.get('description', '')}\n"
        
    prompt = f"""
You are an expert Indian legal advocate. Draft a formal legal complaint in proper Indian court format.

Complainant: {data.get('complainant_name')}, Age: {data.get('age')}, Address: {data.get('complainant_address')}
Accused: {data.get('accused_name')}, Address: {data.get('accused_address')}
Court: {data.get('court_name')}, {data.get('city')}
Date of Incident: {data.get('incident_date')}

Case Description: 
{data.get('description')}

Relevant IPC Sections:
{ipc_str}

Generate a complete, court-ready complaint letter with:
- Proper heading (In the Court of...)
- Subject line
- Respectful salutation
- Complainant background
- Detailed facts of the case (numbered paragraphs)
- IPC sections invoked with explanations
- Prayer/Relief sought
- Declaration of truth
- Date and signature block

Use formal legal language. Be precise and thorough.
"""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Error generating document: {str(e)}"
