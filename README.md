# Deep Research Agent

An intelligent, fully autonomous deep-research assistant capable of producing high-quality, well-structured reports on any topic. Instead of relying on a single prompt, the system mimics the workflow of a real researcher: first clarifying the user’s intent, then planning targeted web searches, gathering information in parallel, and finally synthesizing the findings into a coherent, professional-quality report. The goal is to provide users with dependable, traceable, and deeply reasoned research outputs—far beyond a typical chatbot response.

## Agents

**_Guard Rail_**
Will check if the user query has any inappropriate content or not. Uses gemini-2.0-flash model.

**_Research Elicitator_**
Will ask user additional question to understand the specifics of user query. Uses gemini-2.0-flash model.

**_Planner Agent_**
Will plan 3 web searches that needs to be performed based on the user query and additional information from elicitator. Uses OpenAI gpt-4o-mini model.

**_Search Agent_**
Performs the websearches that was planned by the planner agent.Uses OpenAI gpt-4o-mini model.

**_Writer Agent_**
Writes the markdown report based on the research content from the websearches.

## Research Manager

ResearchManager orchestrates the full deep-research workflow by coordinating multiple specialized AI agents. It begins by analyzing the user’s query and eliciting clarifying questions to fully understand the research intent. Once the requirement is refined, it generates a structured search plan, executes all searches asynchronously, and aggregates the results. Finally, the manager passes the findings to a writing agent that synthesizes everything into a polished, markdown-formatted research report. Throughout the process, ResearchManager yields status updates and intermediate data, making it suitable for streaming interfaces like Gradio.
