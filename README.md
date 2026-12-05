# ELARIS

**Discover opportunities. Understand your match. Make informed decisions.**

ELARIS is an AI-powered opportunity discovery portal for college students, recent graduates, freshers and early-career professionals.

## The student journey

**Explore → Review → Understand your match → Save & track**

ELARIS focuses on internships, entry-level roles, student programmes, research opportunities and credible early-career development programmes. It excludes hackathons, general competitions, general scholarships and senior-level roles from its core discovery experience.

## Product experience

- **Personalised Overview:** opportunity suggestions based on a student's saved interests, preferred career direction, location and work preferences.
- **Discover:** live opportunity search with filters for role type, location, domain, experience, work mode and compensation.
- **My Opportunities:** save individual listings, revisit details and manage a shortlist.
- **Readiness Studio:** compare a profile with a saved listing, a supplied URL or a pasted opportunity description.
- **ELARIS AI:** ask questions in natural language and request opportunity searches.
- **My Profile:** save education, skills, projects, certifications, interests, location and career preferences.

Opportunity cards preserve the original source link. Missing details such as stipend, eligibility, duration or deadlines remain marked as unknown rather than guessed. Users must confirm current status and requirements on the original source before applying.

ELARIS does not submit applications or contact employers. AI readiness is a profile-to-requirement alignment review, not a prediction of shortlisting, hiring or selection.

## Live research and AI

ELARIS uses **Groq Browser Search** with `openai/gpt-oss-20b` to discover current web pages and return source-linked opportunity records. Groq is also used for conversational assistance and profile-to-opportunity readiness analysis.

The browser-search request does not use structured-output mode because Groq Browser Search is not compatible with structured outputs. ELARIS therefore validates the returned JSON, rejects records without valid HTTP(S) source URLs, and deduplicates listings by source URL.

Olostep is no longer required for the primary Discover workflow. The older adapter remains in the repository but is not a required dependency for live opportunity discovery.

## Technology

- Python and Streamlit
- Groq Python SDK and Groq Browser Search
- SQLite
- GitHub Actions for compilation and unit tests

## Setup

1. Install Python 3.10 or newer.
2. Clone this repository and open the project directory.
3. Create and activate a virtual environment.
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and add your Groq API key:

   ```env
   GROQ_API_KEY=your_groq_api_key
   GROQ_MODEL=openai/gpt-oss-20b
   ```

   Keep the real key only in your local `.env` or deployment secrets. Never commit it.

6. Start ELARIS:

   ```bash
   streamlit run app.py
   ```

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

## Reliability principles

- Only absolute HTTP(S) source URLs are accepted for opportunity records.
- Duplicate source URLs are removed.
- Unknown facts are not filled with guesses.
- Search relevance is not presented as a hiring or selection probability.
- Users explicitly choose when to save a listing.
- Application progress is user-managed.
- API keys and personal profile details must not be committed to the repository.

## Submission checklist

- [x] Six-section Streamlit workspace
- [x] Personalised interest-based dashboard
- [x] Groq Browser Search integration for Discover
- [x] Source URL validation and duplicate removal
- [x] Profile and saved-opportunity persistence
- [x] Readiness analysis and conversational assistant
- [ ] Complete local end-to-end test with live Groq Browser Search
- [ ] Confirm deployed app secrets and hosting configuration
- [ ] Record the final demo and review the submission README

---

*ELARIS is a student project. Live search results can be incomplete or outdated; always verify details on the original listing.*
