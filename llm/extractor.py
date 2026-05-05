import os
import json
from datetime import datetime
from typing import List, Optional
from google import genai
from google.genai import types
from loguru import logger
from llm.prompts import EXTRACTION_SYSTEM_PROMPT, DIGEST_SYSTEM_PROMPT
from pydantic import BaseModel, Field

class RegulatoryItem(BaseModel):
    title: str = Field(description="Official document title")
    regulator: str = Field(description="Institution name")
    country: str = Field(description="ISO country code")
    publication_date: str = Field(description="YYYY-MM-DD")
    document_type: str = Field(description="one of [circular, resolution, communication, minute, norm]")
    summary_es: str = Field(description="3-sentence summary in Spanish")
    summary_en: str = Field(description="3-sentence summary in English")
    key_changes: List[str] = Field(description="list of specific rule/rate/limit changes (be precise with numbers)")
    effective_date: Optional[str] = Field(description="when the change takes effect (null if not specified)")
    desk_relevance: List[str] = Field(description="list of applicable desks from [rates, fx, credit, equities, derivatives, compliance, all]")
    urgency: str = Field(description="one of [high, medium, low] based on immediacy of impact")
    action_required: bool = Field(description="does this require any desk action before next market open?")

def get_gemini_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        raise ValueError("GEMINI_API_KEY environment variable is not set correctly.")
    return genai.Client(api_key=api_key)

def extract_regulatory_data(extracted_text: str, regulator: str, date_str: str) -> Optional[dict]:
    """
    Passes extracted document text to Gemini 2.5 Flash to convert into structured JSON.
    """
    if os.environ.get("MOCK_LLM") == "true":
        logger.info(f"MOCK_LLM is enabled. Returning mock JSON for {regulator}.")
        return {
            "title": f"Mock Document {regulator}",
            "regulator": regulator,
            "country": "XX",
            "publication_date": date_str,
            "document_type": "circular",
            "summary_es": "Resumen de prueba en español.",
            "summary_en": "Mock summary in English.",
            "key_changes": ["Cambio 1: 5.0%", "Cambio 2: Límite ajustado"],
            "effective_date": "2024-01-01",
            "desk_relevance": ["compliance", "rates"],
            "urgency": "medium",
            "action_required": False
        }
    
    prompt = EXTRACTION_SYSTEM_PROMPT.format(
        regulator=regulator,
        date=date_str,
        extracted_text=extracted_text
    )
    
    try:
        client = get_gemini_client()
        logger.debug("Calling Gemini 2.5 Flash for extraction")
        
        full_prompt = "You are a meticulous financial regulatory analyst.\n\n" + prompt
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=RegulatoryItem,
                temperature=0.0
            ),
        )
        
        if response.text:
            return json.loads(response.text)
            
        logger.warning("No JSON response found from Gemini.")
        return None
        
    except Exception as e:
        logger.error(f"Error during LLM extraction: {e}")
        return None

def generate_morning_digest(extractions: List[dict]) -> Optional[str]:
    """
    Generates the final multi-document digest based on the list of extractions.
    """
    if not extractions:
        return "NOTHING NEW: No regulatory publications were processed today."
    
    if os.environ.get("MOCK_LLM") == "true":
        logger.info("MOCK_LLM is enabled. Returning mock Markdown digest.")
        return "# MOCK MORNING DIGEST\n\n- **Item 1**: Critical change in rates.\n- **Item 2**: New compliance rules for Brazil.\n\n*This is a mock response because MOCK_LLM=true*"
        
    countries = list(set([item.get("country", "Unknown") for item in extractions]))
    countries_str = ", ".join(countries)
    
    prompt = DIGEST_SYSTEM_PROMPT.format(
        n=len(extractions),
        countries=countries_str,
        json_list_of_extractions=json.dumps(extractions, indent=2, ensure_ascii=False)
    )
    
    try:
        client = get_gemini_client()
        logger.debug("Calling Gemini 2.5 Flash for digest synthesis")
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2
            )
        )
        
        return response.text
        
    except Exception as e:
        logger.error(f"Error generating morning digest: {e}")
        return None
