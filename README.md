# StartupPilot AI 🚀

An AI-powered startup co-pilot that helps founders turn a rough idea into a validated, launch-ready plan.

StartupPilot is designed around the actual work of starting a company: identifying a painful problem, testing demand, understanding customers, choosing a business model, scoping an MVP, planning a launch, and troubleshooting early execution.

## What it helps with

- **Idea & problem validation** — clarify the problem, identify assumptions, assess urgency, and design low-cost validation experiments.
- **Customer discovery** — define an ideal customer profile, write interview questions, and plan outreach.
- **Business model** — explore pricing, revenue streams, costs, and unit-economics assumptions.
- **MVP planning** — prioritize features, define a first version, and create a practical build roadmap.
- **Go-to-market** — select initial channels, craft positioning, and plan first-customer acquisition.
- **Startup setup** — generate an operational checklist for company, finance, product, and launch readiness.
- **Founder problem solver** — structure a current blocker into root causes, options, and next actions.

## Revenue Opportunity Hunter

A dedicated workflow explores monetization opportunities and returns ranked options, a recommended opportunity, a tailored offer/pricing hypothesis, first-customer acquisition steps, a 7-day sprint, and a 30-day revenue experiment. It prioritizes low-budget validation and separates research evidence from assumptions.

The app can use **OpenAI or Anthropic Claude**. Select the provider in the sidebar and enter the corresponding API key for the current session, or configure it in your private local `.env` file.

## Current status

**MVP starter**. The first version is a local Streamlit app with an optional OpenAI API connection. Without an API key, it can still create copy-ready prompts for use with another AI assistant. It does not claim that an idea is validated just because an LLM says so.

## Run locally

1. Use Python 3.10 or newer.
2. Clone the repository.
3. Create and activate a virtual environment.
4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Copy `.env.example` to `.env` and add your API key (optional).
6. Start the app:

```bash
streamlit run app.py
```

You can also enter an API key in the app for the current session. Keys entered in the UI are not written to disk by the application.

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `OPENAI_API_KEY` | Enables AI-generated analysis | Optional |
| `OPENAI_MODEL` | Chat model to use | `gpt-4o-mini` |

## Important

StartupPilot provides research prompts, planning support, and general educational information. It cannot verify market demand without real customer evidence and is not a substitute for legal, tax, accounting, or investment advice. Verify regulatory and incorporation requirements with qualified local professionals.

## Project principles

1. Evidence over founder excitement.
2. Talk to customers before building.
3. Prefer cheap experiments over expensive assumptions.
4. Separate facts, assumptions, and AI-generated hypotheses.
5. Keep the first MVP deliberately small.

## Roadmap

See [ROADMAP.md](docs/ROADMAP.md) and the [Revenue Strategy playbook](docs/REVENUE_STRATEGY.md).

## License

MIT. See [LICENSE](LICENSE).
