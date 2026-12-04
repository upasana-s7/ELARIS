# ELARIS

**Discover opportunities. Understand your match. Decide with confidence.**

ELARIS is an AI-powered opportunity discovery platform for college students, recent graduates, freshers and early-career professionals.

Its core journey is:

**Discover ↔ ELARIS AI → Save opportunities → Readiness Studio → Decide with clarity**

## What ELARIS focuses on

ELARIS is intentionally focused on four opportunity categories:

1. **Internships** — technical and non-technical, beginner-friendly and experienced-student roles.
2. **Entry-level jobs** — fresher roles, graduate trainee programmes and junior positions.
3. **Student programmes** — student ambassador, campus representative and similar early-career programmes.
4. **Training and development** — credible bootcamps, industry training and career-development programmes.

Hackathons, general competitions, general scholarships and senior-level hiring are outside the core product scope.

## Product experience

- **Guided profile setup:** education stage, institution, degree, graduation year, field, experience, skills, certifications, relevant projects, interests, location, work preferences and career direction, reused for opportunity matching.
- **Overview:** a focused workspace for saved-opportunity activity and a clear path into discovery.
- **Six-section navigation:** Overview, Discover, My Opportunities, Readiness Studio, ELARIS AI and My Profile.
- **Architectural Editorial design:** warm ivory surfaces, charcoal typography, terracotta and muted cobalt accents, with a compact left navigation rail.
- **ELARIS AI:** conversational questions and natural-language opportunity research using the same source-aware research pipeline as Discover.
- **Readiness Studio:** independent assessments from a saved opportunity, a supplied opportunity URL or pasted opportunity description.
- **Opportunity detail view:** a dedicated review page for eligibility, skills, compensation, duration, responsibilities, benefits, deadline, fit guidance, source evidence and unknown details.
- **Opportunity discovery:** natural-language research brief with category, location, experience, work-mode and compensation preferences.
- **Evidence-led results:** source links, eligibility, skills, deadlines, fit explanation, verification status and unknown details.
- **Saved opportunities:** explicitly approve and save opportunities to a personal shortlist, open full details, filter by status and remove items when no longer relevant.
- **Application tracker:** manually track statuses from Saved and Preparing through Applied, Assessment, Interview and final outcomes; record validated dates, notes, resume version and next action. A selected opportunity can move into the tracker from its detail page.
- **AI readiness review:** compare a user's profile with one specific opportunity; explain matching requirements, gaps, eligibility uncertainty and missing profile information.
- **Human control:** ELARIS does not submit applications or contact organisations on the user's behalf.

The AI readiness review provides profile-to-requirement alignment guidance, not a probability of shortlisting, interview, hiring or selection. It separates confirmed gaps from information not supplied in the profile. Opportunity and application statuses are user-managed; ELARIS does not claim access to employer application systems.

## Research workflow and APIs

Groq creates focused research plans and evaluates opportunity fit. Olostep Search discovers source links and Olostep Scrape extracts page content from a limited shortlist. ELARIS preserves original source URLs and displays missing details rather than inventing them.

The Olostep adapter limits search results and page extraction to control usage. A successful scrape means page text was retrieved; it does not guarantee every opportunity claim is accurate or current. Users should inspect original sources before applying.

API checks are manual and are not run automatically. The Olostep connection check uses one search request (5 credits). A connection check confirms basic access only; a full research run is still needed to validate the complete workflow.

## Technology

- Python and Streamlit
- Groq API (Groq Python SDK; openai/gpt-oss-20b)
- Olostep Search and Scrape API
- SQLite
- GitHub

## Project structure

~~~text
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
│   └── opportunity.py
├── tests/
│   ├── test_opportunity.py\n│   └── test_readiness.py
└── tools/
    └── web_search.py
~~~

## Setup

1. Install Python 3.10 or newer.
2. Clone this repository.
3. Create and activate a virtual environment.
4. Install dependencies:

   ~~~bash
   pip install -r requirements.txt
   ~~~

5. Copy .env.example to .env and add your own keys. For Streamlit Community Cloud, add the same values in the app's Secrets settings:

   ~~~env
   GROQ_API_KEY=your_groq_api_key
   GROQ_MODEL=openai/gpt-oss-20b
   OLOSTEP_API_KEY=your_olostep_api_key
   ~~~

   Keep the real key only in your local `.env` or the deployment secrets manager; never commit it.

6. Start the application:

   ~~~bash
   streamlit run app.py
   ~~~

Run the unit tests with:

~~~bash
python -m unittest discover -s tests -v
~~~

Never commit your real .env file or expose API keys in source code, screenshots, logs or public issues. For deployment, use the hosting platform's secrets manager.

## Reliability and safety principles

- Original HTTP(S) source URLs are preserved.
- Search snippets are not treated as verified page content.
- Missing eligibility, deadlines, compensation, location and skills remain unknown rather than being guessed.
- Fit scores are guidance, not guarantees of eligibility or selection.
- Saving requires an explicit user action; duplicate source URLs are not saved twice.
- Application stages and interview updates are entered by the user.
- No automatic applications, emails or external submissions.
- User profile and application progress are stored in the local SQLite database.

## Build status

- [x] Groq planning and fit-evaluation modules
- [x] Olostep search and page-extraction adapter
- [x] Opportunity schema and source-evidence handling
- [x] Six-section Streamlit workspace navigation and Architectural Editorial visual foundation
- [x] Guided profile setup and persistence
- [x] Contextual dashboard next steps
- [x] Dedicated opportunity detail view
- [x] Saved opportunities, removal and application-stage tracking
- [x] Evidence-led AI readiness review for a specific opportunity
- [x] Standalone Readiness Studio inputs (saved listing, URL, pasted description)
- [x] Conversational ELARIS AI with opportunity-search handoff
- [x] Extended opportunity details and backward-compatible SQLite columns
- [x] Backward-compatible SQLite migration
- [ ] Validate navigation, onboarding, detail, shortlist and tracker flows in the local running app
- [ ] Run live API and end-to-end research tests
- [ ] Add automated workflow tests for application tracking and profile flows
- [ ] Prepare a recorded end-to-end demo

---

*ELARIS is a work in progress. Features are considered validated only after testing in the running application.*
