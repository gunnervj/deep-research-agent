import gradio as gr
import asyncio
from dotenv import load_dotenv
from research_elicitator import AdditionalResearchRequirements
from research_manager import ResearchManager
from guardrail_agent import guardrail_agent
from agents import Runner

load_dotenv(override=True)

async def run(query: str) -> AdditionalResearchRequirements:
    """
    Performs elicitation and asks users 3 questions to iron-out more details on query.
    """
    try:
        async for chunk in ResearchManager().perform_elicitation(query):
            if isinstance(chunk, AdditionalResearchRequirements):
                return chunk
    except Exception as e:
        error_msg = str(e)
        if "explicit" in error_msg.lower() or "inappropriate" in error_msg.lower() or "guardrail" in error_msg.lower():
            raise gr.Error("Your query contains inappropriate content. Please provide a research topic that is appropriate and professional.")
        raise

async def continue_research(query: str, questions: list[str], answers: list[str]):
    """
    Perform research on the query
    """
    pairs = [
        f"question: \n {q} \nanswer: \n{a}"
        for q, a in zip(questions, answers)
        if a is not None and str(a).strip() != ""
    ]
    query = query + "\n some additional information regarding query that the user expects in answer: \n " 
    + "\n\n".join(pairs)
    async for chunk in ResearchManager().run(query):
       yield chunk

def validate_not_empty(text):
    if not text.strip():
        raise gr.Error("Research topic cannot be empty")

async def check_guardrail(query: str):
    """Check if the query triggers the guardrail and raise Gradio error if it does"""
    try:
        result = await Runner.run(guardrail_agent, query)
        is_explicit_content = result.final_output.is_explicit_content
        if is_explicit_content:
            raise gr.Error("Your query contains inappropriate content. Please provide a research topic that is appropriate and professional.")
    except gr.Error:
        raise
    except Exception as e:
        pass

def hide_button(text: str):
    validate_not_empty(text)
    return gr.update(visible=False)

with gr.Blocks(theme=gr.themes.Default(primary_hue="sky")) as ui:
    gr.Markdown("# Deep Research")
    query_textbox = gr.Textbox(label="What topic would you like to research?")
    run_button = gr.Button("Run", variant="primary")
    run_button.click(fn=hide_button, inputs = query_textbox, outputs=run_button)


    @gr.render(inputs=query_textbox, triggers=[run_button.click] )
    def on_run(query: str):
        validate_not_empty(query)
        asyncio.run(check_guardrail(query))
        additional_questions = asyncio.run(run(query))
        answer_boxes = []
        gr.Markdown("### Additional Questions")
        for q in additional_questions.questions:
            gr.Markdown(f"**{q}**")
            box = gr.Textbox(label="Your answer")
            answer_boxes.append(box)
        
        with gr.Row():
           reasearch_button = gr.Button("Run Deep Research")
        with gr.Row():
           report = gr.Markdown(label="Report")
        questions_list = additional_questions.questions
        query_value = query
        
        async def perform_research(*answers):
            async for chunk in continue_research(query_value, questions_list, list(answers)):
                yield chunk
        
        reasearch_button.click(
            fn = perform_research,
            inputs = answer_boxes,
            outputs = [report]
        )

ui.launch(inbrowser=True)