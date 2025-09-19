def build_crewai_task():
    try:
        from crewai import Agent, Task, Crew, Process  # type: ignore
    except Exception:
        def _no_crewai(_path):
            raise RuntimeError("CrewAI not installed. Install dependencies to run full mode.")
        return _no_crewai

    analyst = Agent(
        role="Financial Analyst",
        goal=("Extract revenue, profit and EPS from the uploaded report and summarize."),
        backstory=("You analyze quarterly results and return concise JSON."),
        verbose=False
    )

    def _run(pdf_path: str):
        prompt = f"""Analyze the financial document at: {pdf_path}
1) Extract revenue, net income/profit, EPS with numbers.
2) Mention YoY/QoQ trends if present.
Return JSON with keys: revenues(list), profits(list), eps(list), summary(str)."""
        task = Task(description=prompt, agent=analyst, expected_output="JSON")
        crew = Crew(agents=[analyst], tasks=[task], process=Process.sequential)
        result = crew.kickoff()
        return {"raw": str(result)}
    return _run