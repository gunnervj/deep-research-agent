from agents import gen_trace_id, Runner
from planner_agent import planner_agent, WebSearchItem, WebSearchPlan
from writer_agent import writer_agent, ReportData
from research_elicitator import research_elicitator, AdditionalResearchRequirements
import asyncio
import search_agent

class ResearchManager:

    async def perform_elicitation(self, query):
        """ Run the deep research process, yielding the status updates and the final report"""
        trace_id = gen_trace_id()
        print(f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}")
        yield f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"
        print("Thinking about the research for any additional clarification")
        yield("Thinking about the research for any additional clarification")
        yield("Need additional information regarding the research query for better research and output..")
        additional_questions = await self._clarify_requirement(query)
        yield additional_questions

    async def run(self, query: str):
        print("Starting research...")
        yield "Starting deep research..."
        yield "Planning searches..."
        search_plan = await self.plan_searches(query)
        yield "Searches planned, starting to search..."
        search_results = await self.perform_searches(search_plan)
        yield "Searches complete, writing report..."
        report = await self.write_report(query, search_results)
        yield report.markdown_report
    
    
    async def _clarify_requirement(self, query: str) -> AdditionalResearchRequirements:
        """ Look for additional questions that can help clarify the research requirement"""
        print("looking for additional questions..")
        result = await Runner.run(research_elicitator , f"Query: {query}")
        additionalQuestions: AdditionalResearchRequirements = result.final_output_as(AdditionalResearchRequirements)
        print(f"Will ask user {len(additionalQuestions.questions)} additional questions")
        for index, question in enumerate(additionalQuestions.questions):
            print(f"{index}) {question}")
        return additionalQuestions
    
    async def plan_searches(self, query: str) -> WebSearchPlan:
        """ Plan the searches to perform for the query """
        print("Planning searches...")
        result = await Runner.run ( planner_agent, f"Query: {query}")
        print(f"Will perform {len(result.final_output.searches)} searches")
        return result.final_output_as(WebSearchPlan)

    async def perform_searches(self, search_plan: WebSearchPlan) -> list[str]:
        """ Perform the searches to perform for the query """
        print("Searching....")
        num_completed = 0
        tasks = [asyncio.create_task(self.search(item)) for item in search_plan.searches]
        results = []
        for task in asyncio.as_completed(tasks):
            result = await task
            if result is not None:
                results.append(result)
            num_completed += 1
            print(f"Searching... {num_completed}/{len(tasks)} completed")
        print("Finished searching")
        return results

    async def search(self, item: WebSearchItem) -> str | None:
        """ Perform a search for the query """
        input = f"Search term: {item.query}\nReason for searching: {item.reason}"
        try:
            result = await Runner.run(
                search_agent,
                input
            )
            return str(result.final_output)
        except Exception:
            return None

    async def write_report(self, query: str, search_results: list[str]) -> ReportData:
        """ Write the report for the query """
        print("Thinking about report ....")
        input = f"Original query: {query}\nSummarized search results: {search_results}"
        result = await Runner.run(
            writer_agent,
            input
        )

        print("Finished writing report")
        return result.final_output_as(ReportData)


