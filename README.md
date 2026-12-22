# AI-code-reviewer


## LangChain, LangGraph, and LangSmith

This project already uses **LangChain** (`langchain-anthropic` and
`langchain-core`) for Claude prompts/model calls and **LangGraph** for the
parallel security, bug, performance, and code-quality review workflow.

**LangSmith** is added as an optional observability layer. It can record
LangChain/LangGraph traces so you can inspect agent runs, latency, errors,
and model activity.

### Enable LangSmith

1. Create a LangSmith account and generate an API key.
2. Add the following values to your local `.env` file:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=ai-code-reviewer
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

3. Restart the backend and trigger a test pull request review.
4. Open the `ai-code-reviewer` project in LangSmith to inspect traces.

Tracing is **disabled by default**. Do not enable it until your organization
approves sending prompts and pull-request code to LangSmith. Traces may
contain source code, file paths, repository context, and model outputs.
Never put the LangSmith API key in frontend code or commit `.env`.

If you do not want cloud tracing, leave `LANGSMITH_TRACING=false`; the
reviewer continues to run with its existing LangChain/LangGraph workflow.
