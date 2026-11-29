# ELARIS

**Discover with clarity. Move with confidence.**

ELARIS is an AI-powered opportunity research agent designed to help students discover, evaluate, and prepare for internships and early-career opportunities.

Rather than acting as a simple listings page, ELARIS is being built around a controlled agent workflow:

1. Understand a student's goals and constraints.
2. Create a focused research plan.
3. Search and inspect relevant opportunity sources.
4. Extract key details and evaluate fit.
5. Show evidence and unknowns so the student can verify claims.
6. Let the student approve opportunities before saving them.
7. Keep approved opportunities in a personal tracker.

ELARIS will not submit applications or contact organizations automatically.

## Current build status

This repository contains the initial Streamlit application scaffold, Gemini-based planning and evaluation modules, SQLite persistence, configuration, and the web-search adapter interface.

**The live Olostep search adapter is not connected yet.** The application currently fails closed rather than inventing results. Provider request handling, source verification, and end-to-end testing are the next implementation steps.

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
├── tools/
│   └── web_search.py
├── database/
│   └── db.py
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

5. Copy .env.example to .env and add your API keys:

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   OLOSTEP_API_KEY=your_olostep_api_key
   ```

6. Start the application:

   ```bash
   streamlit run app.py
   ```

Never commit your real .env file or expose API keys in source code, screenshots, logs, or public issues.

## Safety and reliability principles

- Source URLs should be retained for every opportunity.
- Missing eligibility, deadline, payment, or location details must be marked as unknown, not guessed.
- Opportunity fit scores are guidance, not guarantees of eligibility.
- Students remain in control: saving an opportunity requires an explicit action.
- No automatic applications, emails, or external submissions.

## Roadmap

- [x] Initial Streamlit interface and project structure
- [x] Gemini planning and fit-evaluation modules
- [x] SQLite saved-opportunity tracker
- [ ] Connect Olostep search and page extraction
- [ ] Normalize opportunity details and preserve source evidence
- [ ] Add verification and retry/fallback handling
- [ ] Improve agent activity log and approval flow
- [ ] Add tests for successful searches, missing data, duplicates, and provider failures
- [ ] Prepare a recorded end-to-end demo

---

*ELARIS is a work in progress. Features listed in the roadmap are not represented as complete until implemented and tested.*
