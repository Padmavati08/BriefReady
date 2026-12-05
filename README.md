BriefReady

Turn unclear project requests into clear, actionable briefs.


BriefReady is an AI-powered requirement clarification tool that transforms informal client requests into structured, actionable project briefs.

It helps development teams understand what the client has explicitly requested, identify vague or unresolved decisions, and prepare focused questions before starting a project.

🌐 **Live Demo:** https://teamnova-briefready-round2.streamlit.app/

---

## The Problem

Client requests are often incomplete, vague, or ambiguous.

Statements such as "Build a professional website as soon as possible" do not provide enough clarity for a development team to define scope, estimate work, or plan delivery.

Misunderstandings at this stage can lead to scope creep, rework, delays, and unmet expectations.

## Our Solution

BriefReady analyzes the client's original request and organizes information into three categories:

- **Confirmed:** Requirements explicitly supported by the client's request.
- **Unclear:** Requirements that contain ambiguity, subjective expectations, or unresolved decisions.
- **Missing:** Important client decisions that have not been provided.

It then generates an editable project brief, an interactive deliverables checklist, and prioritised clarification questions.

## Key Features

### 1. AI-Powered Requirement Analysis
- Analyzes informal project descriptions.
- Identifies individual requirements.
- Classifies requirements as Confirmed, Unclear, or Missing.
- Preserves the original client request.

### 2. Evidence-Based Classification
- Attaches original source quotations to Confirmed and Unclear requirements.
- Validates evidence against the original request.
- Avoids fabricating evidence for Missing information.

### 3. Editable Project Brief
- Generates a structured project brief.
- Separates confirmed scope from unresolved decisions.
- Includes project overview, scope, timeline, budget, and acceptance criteria.
- Allows users to review and edit the generated brief.

### 4. Interactive Deliverables Checklist
- Creates tasks based on confirmed requirements.
- Allows task descriptions to be edited.
- Supports task completion tracking.
- Displays checklist progress.

### 5. Prioritised Client Questions
- Generates questions to resolve important uncertainties.
- Organizes questions by priority.
- Helps teams clarify project expectations before development.

## How It Works

1. Paste the original client request.
2. Run AI-powered requirement analysis.
3. Review Confirmed, Unclear, and Missing requirements.
4. Generate the project brief, checklist, and clarification questions.
5. Edit, review, and download the generated documents.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend and application interface | Streamlit |
| Programming language | Python |
| AI model | Qwen 3.5 397B |
| AI API integration | Adaption SDK |
| Environment configuration | python-dotenv |
| Version control | Git and GitHub |
| Deployment | Streamlit Community Cloud |

## Project Structure

```text
BriefReady/
│
├── app.py
├── analyzer.py
├── brief_generator.py
├── requirements.txt
├── .gitignore
└── README.md
```

- `app.py` — Streamlit application interface and workflow.
- `analyzer.py` — AI-powered requirement analysis and validation.
- `brief_generator.py` — Project brief, checklist, and question generation.
- `requirements.txt` — Python dependencies.
- `.gitignore` — Excludes environment files and unnecessary generated files.

## Run Locally

### Prerequisites
- Python 3.10 or later
- Git
- An Adaption API key

### 1. Clone the repository

```bash
git clone https://github.com/Padmavati08/BriefReady.git
cd BriefReady
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project root:

```env
ADAPTION_API_KEY=your_actual_api_key
```

Keep your API key private. Never commit `.env` to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Design Principles

BriefReady follows an evidence-first approach:

- Preserve the client's original wording.
- Do not invent requirements or source evidence.
- Separate confirmed scope from unresolved decisions.
- Avoid unnecessary industry-specific assumptions.
- Distinguish client decisions from internal technical decisions.
- Generate actionable clarification questions.

## Team Nova

**Project:** BriefReady

## Future Scope

Potential future improvements include:

- Advanced contradiction detection.
- Reusable project templates.
- More interactive requirement clarification.
- Improved evidence validation and edge-case handling.
- Enhanced export and document formatting.

---

**BriefReady — Clarity before development.**
