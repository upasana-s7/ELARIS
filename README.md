# ELARIS

**Discover with clarity. Move with confidence.**

ELARIS is an AI-powered opportunity research agent designed to help students discover, evaluate, and prepare for internships and early-career opportunities.

Rather than acting as a simple listings page, ELARIS is built around a controlled agent workflow:

1. Understand a student's goals and constraints.
2. Create a focused research plan with Gemini.
3. Search the live web with Olostep.
4. Extract source-page content from a limited shortlist.
5. Normalize opportunity details and evaluate fit.
6. Show source evidence and unknowns so the student can verify claims.
7. Let the student approve opportunities before saving them.
8. Keep approved opportunities in a SQLite tracker.

ELARIS will not submit applications or contact organizations automatically.

## Current build status

The repository includes the Streamlit application, Gemini-based planning and evaluation, the Olostep Search and Scrape REST API adapter, a canonical opportunity schema, SQLite persistence with backward-compatible migration, explicit approval before saving, and initial unit tests.

The Olostep adapter uses the documented `POST /v1/searches` endpoint to discover links and `POST /v1/scrapes` to extract Markdown from a shortlist. Search is limited to five results per query and page extraction to three results per query to keep usage controlled. A successful scrape means page text was retrieved; it does not guarantee that every opportunity claim is true or current. ELARIS therefore displays verification status and unknown details for human review.

The repository includes an in-app **Test API connections** action. It makes a small live Gemini request and one Olostep Search request (5 Olostep credits; it does not scrape a page). A successful connection test confirms authentication and basic endpoint access, but a full research run is still needed to validate the complete workflow against your account.

## Technology

- Python
- Streamlit
- Google Gemini API (`google-genai`) for planning and fit evaluation
- Olostep API for live web search and page extraction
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

5. Copy `.env.example` to `.env` and add your own keys:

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

Never commit your real `.env` file or expose API keys in source code, screenshots, logs, or public issues. For deployment, use the hosting platform's secrets manager instead of uploading `.env`.

## Opportunity record

Each normalized record carries a consistent set of fields:

- Role/title and organization
- Opportunity type, location, and work mode
- Eligibility, required skills, compensation, and deadline
- Original source URL and available source evidence
- Verification status, fit score, fit explanation, and unknown details

Missing facts remain `Unknown`; they are not silently inferred. Only absolute HTTP(S) source URLs are accepted for saving. The AI evaluator must preserve the original source URL.

## Safety and reliability principles

- Source URLs are retained from the original search records.
- Search-result snippets are not treated as verified page content.
- Missing eligibility, deadline, compensation, or location details must be marked unknown, not guessed.
- Page extraction confirms that text was retrieved, not that every claim is accurate or current.
- Opportunity fit scores are guidance, not guarantees of eligibility.
- Students remain in control: saving an opportunity requires an explicit approval action.
- Duplicate source URLs are not saved twice.
- No automatic applications, emails, or external submissions.
- Search and scrape result counts are bounded to control API usage.

## Roadmap

- [x] Initial Streamlit interface and project structure
- [x] Gemini planning and fit-evaluation modules
- [x] Canonical opportunity schema and record normalization
- [x] SQLite tracker with backward-compatible schema migration
- [x] Explicit approval flow and expanded opportunity details
- [x] Initial unit tests for URL validation and normalization
- [x] Olostep search and page-extraction adapter
- [x] Add in-app live Gemini and Olostep connection checks\n- [ ] Run live API tests with private keys
- [ ] Add workflow tests for duplicates, missing data, and provider failures
- [ ] Prepare a recorded end-to-end demo

---

*ELARIS is a work in progress. A feature is not considered fully validated until it has been tested in the running application.*
