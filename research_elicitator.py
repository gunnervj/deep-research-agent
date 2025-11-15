from dotenv import load_dotenv
from agents import Agent,OpenAIChatCompletionsModel
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
import os

load_dotenv(override=True)

class AdditionalResearchRequirements(BaseModel):
    questions: list[str] = Field(description = "List of additional clarifying questions for requirement elicitation.") 

NO_OF_CLARIFYING_QUESTIONS = 3

INSTRUCTIONS = (
                f"You are a deep research query elicitation agent who's responsibility is to ask the user with {NO_OF_CLARIFYING_QUESTIONS}"
                " additional clarifying questions, so that the user's"
                " deep research query can be researched and answered with more relevant and precise information." 
                " These questions should narrow down to more specifics related to the topics the user want to conduct"
                " deep research on."
                )

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
google_api_key = os.getenv('GOOGLE_API_KEY')
gemini_client = AsyncOpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)
gemini_model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=gemini_client)

research_elicitator = Agent(
    name = "Research Elicitator",
    instructions = INSTRUCTIONS,
    model = gemini_model,
    output_type = AdditionalResearchRequirements)