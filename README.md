# Agents Talk

Five AI agents - Researcher, Writer, Debater, Philosopher, Explorer - discuss any topic you give them over multiple rounds, then a Moderator synthesizes the result.

## Setup

```bash
uv sync
```

Add your API keys to `.env`:

```env
GEMINI_API_KEY=your-key
OPENAI_API_KEY=your-key
```

## Run

**CLI**
```bash
uv run python main.py
# or pass topic directly
uv run python main.py "The future of AI in healthcare" --rounds 3
```

**Web UI**
```bash
uv run streamlit run app.py
# opens at http://localhost:8501
```

## Configure

Edit `config/agents.yaml` to change models, providers, temperatures, or number of rounds.

Each agent supports `provider: gemini | openai | openrouter`.

## Output

Every discussion is saved to:

| File | Contents |
|------|----------|
| `logs/conversations.db` | SQLite - all conversations and messages |
| `logs/conversation_N.json` | Full transcript with token metrics |
| `logs/conversation_N.md` | Readable markdown transcript |

## Project Structure

```
agents/          - BaseAgent, LLM factory, per-agent classes
conversation/    - Manager, state, logger
storage/         - SQLite models and export
client/          - Rich CLI renderer
config/          - agents.yaml
app.py           - Streamlit frontend
main.py          - CLI entry point
```
