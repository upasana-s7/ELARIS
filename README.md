# ELARIS

**Discover with clarity. Move with confidence.**

ELARIS is an AI-powered opportunity research agent designed to help students discover, evaluate, and prepare for internships and early-career opportunities.

Rather than acting as a simple listings page, ELARIS is being built around a controlled agent workflow:

1. Understand a student's goals and constraints.
2. Create a focused research plan.
3. Search and inspect relevant opportunity sources.
4. Normalize opportunity details and evaluate fit.
5. Show evidence and unknowns so the student can verify claims.
6. Let the student approve opportunities before saving them.
7. Keep approved opportunities in a personal tracker.

ELARIS will not submit applications or contact organizations automatically.

## Current build status

The repository includes the initial Streamlit application, Gemini-based planning and evaluation, a canonical opportunity schema, SQLite persistence with a migration path for existing databases, explicit approval before saving, and unit tests for record normalization.

**The live Olostep search adapter is not connected yet.** Provider request handling, source-page extraction, verification, and end-to-end testing remain in progress. The app currently fails closed rather than inventing search results.

## Technology

- Python
- Streamlit
- Google Gemini API (google-genai)
- Olostep API (web search and page extraction — integration in progress)
- SQLite
- GitHub

## Project structure

```text
ELARIS/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── agent/
│   ├── planner.py
│   ├── evaluator.py
│   └── workflow.py
├── database/
│   └── db.py
├── models/
│   ├── __init__.py
│   └── opportunity.py
├── tests/
│   └── test_opportunity.py
├── tools/
│   └── web_search.py
└── utils/
    └── helpers.py
```

## Setup

1. Install Python 3.10 or newer.
2. Clone this repository.
3. Create and activate a virtual environment.
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and add your API keys:

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   OLOSTEP_API_KEY=your_olostep_api_key
   ```

6. Start the application:

   ```bash
   streamlit run app.py
   ```

Run the schema/normalization unit tests with:

```bash
python -m unittest discover -s tests -v
```

Never commit your real `.env` file or expose API keys in source code, screenshots, logs, or public issues.

## Opportunity record

Each normalized record carries a consistent set of fields:

- Role/title and organization
- Opportunity type, location, and work mode
- Eligibility, required skills, compensation, and deadline
- Original source URL and available source evidence
- Verification status, fit score, fit explanation, and unknown details

Missing facts remain `Unknown`; they are not silently inferred. Only absolute HTTP(S) source URLs are accepted for saving. The AI evaluator is not allowed to replace the original source URL.

## Safety and reliability principles

- Source URLs are retained from the original search records.
- Missing eligibility, deadline, compensation, or location details must be marked as unknown, not guessed.
- Opportunity fit scores are guidance, not guarantees of eligibility.
- Students remain in control: saving an opportunity requires an explicit approval action.
- Duplicate source URLs are not saved twice.
- No automatic applications, emails, or external submissions.

## Roadmap

- [x] Initial Streamlit interface and project structure
- [x] Gemini planning and fit-evaluation modules
- [x] Canonical opportunity schema and record normalization
- [x] SQLite tracker with backward-compatible schema migration
- [x] Explicit approval flow and expanded opportunity details
- [x] Initial unit tests for URL validation and normalization
- [ ] Connect Olostep search and page extraction
- [ ] Add source verification and retry/fallback handling
- [ ] Add workflow tests for duplicates, missing data, and provider failures
- [ ] Prepare a recorded end-to-end demo

---

*ELARIS is a work in progress. Features listed in the roadmap are not represented as complete until implemented and tested.*