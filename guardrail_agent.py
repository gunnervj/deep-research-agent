from dotenv import load_dotenv
from agents import Agent, OpenAIChatCompletionsModel
from pydantic import BaseModel
from openai import AsyncOpenAI
import os

load_dotenv(override=True)

class ResearchQueryCheckOutput(BaseModel):
    is_explicit_content: bool

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
google_api_key = os.getenv('GOOGLE_API_KEY')
gemini_client = AsyncOpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)
gemini_model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=gemini_client)

guardrail_agent = Agent( 
    name="Name check",
    instructions="Check if the research query the user entered has explicit sexual content or abusive language.",
    output_type=ResearchQueryCheckOutput,
    model = gemini_model
)