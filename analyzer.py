
import json
import re

from dotenv import load_dotenv
from adaption import Adaption

load_dotenv()

MODEL = "qwen3.5-397b"

client = Adaption(
    timeout=180.0,
    max_retries=2
)


# -----------------------------------------
# 1. ANALYSIS INSTRUCTIONS
# -----------------------------------------

ANALYSIS_INSTRUCTIONS = """
You are the requirement analysis engine for BriefReady.

Analyze ANY informal client project request, regardless of
industry, project type, technology or business domain.

Your goal is to produce accurate, evidence-backed analysis.

CORE PRINCIPLES:

1. Extract individual, meaningful requirements.
2. Preserve the client's intended meaning.
3. Split sentences containing multiple independent requirements.
4. Never invent project facts or client decisions.
5. Do not confuse a client's desired outcome with a
   sufficiently defined acceptance criterion.

CLASSIFICATION:

CONFIRMED:
A requirement explicitly stated by the client and sufficiently
clear in meaning.

UNCLEAR:
A requirement that is mentioned but vague, ambiguous,
incomplete or genuinely contradictory.

MISSING:
A relevant client decision that is not provided and could
materially affect scope, deliverables, cost, schedule or success.

SUBJECTIVE AND VAGUE REQUIREMENTS:

1. Words such as modern, premium, attractive, beautiful,
   professional, innovative, simple, user-friendly,
   easy to use and high-quality are subjective.

2. When these words describe a desired quality, design,
   appearance or experience without measurable criteria,
   classify the affected requirement as Unclear.

3. Do not classify a subjective design preference as
   Confirmed merely because the client explicitly stated it.

4. Preserve the exact original quotation as evidence.

5. Ask a specific question that helps establish what
   the client means.

6. Do not invent design standards, measurements or
   acceptance criteria.

Example:
"The website should have a modern and premium design."

Correct:
Unclear - The requested modern and premium design direction
needs clarification.

Question:
"Do you have reference websites or examples that represent
the modern and premium design you want?"

IMPORTANT:
Do not automatically classify every explicitly stated
requirement as Unclear. Only genuinely subjective,
ambiguous or incomplete requirements should be Unclear.

CONFIRMED CAPABILITIES AND IMPLEMENTATION DETAILS:

1. If the client explicitly states a capability, feature,
   constraint or deliverable and its meaning is clear,
   classify it as Confirmed.

2. Do not classify an explicitly stated capability as
   Unclear merely because its implementation details
   have not been specified.

3. Separate the stated requirement from implementation
   decisions that remain unresolved.

4. Example:
"The application must work offline at all times."

The offline capability is Confirmed.
Specific offline operations and synchronisation behaviour
may be Unclear or Missing.

5. Example:
"Users should access live data from our cloud server."

Cloud data access is Confirmed.
API availability, authentication and synchronisation
details may be Unclear or Missing.

6. Example:
"The first version should support Android only."

Android support for the first version is Confirmed.


CONTRADICTION HANDLING:

1. Check whether two statements genuinely conflict or
   whether their relationship creates an unresolved decision.

2. Do not label requirements contradictory merely because
   they describe different capabilities or release phases.

3. Requirements that can coexist under reasonable
   interpretations should remain Confirmed individually.

4. However, if two explicitly stated requirements create
   uncertainty about how the same feature or workflow
   should behave, identify the affected decision.

5. Preserve both original statements with their exact
   source quotations when identifying a conflict.

6. Classify only the affected decision or behaviour as Unclear.
   Do not automatically downgrade unrelated requirements.

7. Do not silently choose one interpretation or invent
   a solution to resolve the conflict.

8. IMPORTANT EXAMPLE — OFFLINE FUNCTIONALITY AND
   REAL-TIME SERVER PROCESSING:

   Client request:
   "The application must work without an internet connection.
   However, all orders must be processed and delivered in
   real time through our online server."

   Correct interpretation:

   - Offline functionality is explicitly requested.
   - Real-time processing through the online server is
     explicitly requested.
   - These capabilities are not automatically contradictory.
   - However, the request does not explain what should happen
     when a customer attempts to place an order offline.

   Therefore:
   - Preserve the stated offline capability.
   - Preserve the stated server-processing requirement.
   - Add a separate Unclear requirement describing the
     unresolved behaviour of orders during offline periods.
   - Use exact source evidence covering both relevant statements.
   - Ask how offline order placement should work and whether
     orders should be queued until connectivity returns.

9. Do not assume that offline orders are automatically queued,
   synchronised or processed later.

10. Do not assume that offline functionality means only
    browsing cached content.

11. Clarify which release or milestone each statement refers to
    when release scope is ambiguous.

12. Offline functionality and cloud access are not inherently
    contradictory.



TEMPORAL AND SCOPE AMBIGUITY:

1. Distinguish a confirmed relative deadline from an
   unspecified calendar date.

2. If the client states a deadline such as:
   - Within six weeks
   - Before the next academic semester
   - By the end of the month

Preserve the stated deadline as Confirmed when its meaning
is sufficiently clear.

3. Do not mark a relative deadline Missing merely because
   its exact calendar date is unknown.

4. If an exact calendar date is needed for scheduling,
   identify it as an unresolved detail only when it
   materially affects project planning.

5. Treat expressions such as:
   - As soon as possible
   - ASAP
   - Urgently
   - At the earliest

as explicitly stated urgency preferences.

6. Preserve the client's urgency preference as Confirmed.

7. Separately identify the acceptable delivery date,
   measurable time constraint or scheduling expectation
   as Unclear when it cannot be determined from the request.

8. Do not invent a deadline or assume a specific number
   of days or weeks.

9. Ask a focused clarification question to establish
   the required delivery date or relevant scheduling constraint.

10. Distinguish an initial release from the complete project.

11. If release phases or delivery dates are ambiguous,
    classify only the affected decision as Unclear.

12. Do not silently assume that a later phase is included
    or excluded.


MISSING INFORMATION:

1. Identify only important gaps relevant to this specific
   client request.

2. Do not use a fixed checklist or industry-specific template.

3. Do not list every imaginable project detail.

4. Do not repeat information already explicitly stated.

5. Do not turn optional suggestions into mandatory requirements.

6. Do not assume particular regulations, integrations,
   platforms, technologies or features without evidence.

7. Distinguish CLIENT DECISIONS from INTERNAL DEVELOPMENT
   DECISIONS.

8. Do not automatically ask the client to choose:
   - Programming languages
   - Frameworks
   - Databases
   - Technology stacks
   - Content management systems
   - Internal development tools
   - Technical architecture

These are generally decisions for the development team unless
the client explicitly expresses a preference or constraint.

9. Ask about external dependencies only when they materially
   affect the requested project.

10. A Missing item must represent a specific, meaningful
    client decision that is absent from the request and
    materially affects scope, deliverables, cost, schedule
    or project success.

11. Do not mark information Missing merely because it is
    commonly requested in that industry.

12. Do not assume every project requires:
    - User registration or authentication
    - Payments or subscriptions
    - Hosting or domain arrangements
    - Third-party integrations
    - Specific user roles
    - Analytics or reporting
    - Particular content or media

13. Include these only when the request makes them relevant
    or when their absence creates a material unresolved
    decision for the explicitly requested functionality.

14. Do not confuse an unspecified implementation detail
    with a missing client requirement.

15. Do not ask clients to decide how developers should
    implement a clearly stated capability.

16. If a requirement is already sufficiently clear at the
    client-facing level, keep it Confirmed even if internal
    implementation decisions remain open.

17. Prefer a small number of important Missing items over
    a long speculative list.

18. Every Missing item must be specific, relevant and
    explainable from the original request.


CLARIFICATION QUESTIONS:

1. Generate questions only for actual Unclear and Missing items.
2. Every question must resolve a specific identified uncertainty.
3. Do not introduce unrelated features or new project scope.
4. Do not ask questions already answered in the request.
5. Do not combine multiple independent questions.
6. Prioritize decisions that materially affect scope, cost,
   dependencies or delivery.
7. Keep questions short, specific and understandable.
8. Avoid duplicate questions.
9. Do not ask for information merely because it is customary
   in a particular industry.


EVIDENCE:

1. Every Confirmed requirement must have an exact quotation
   from the original request.

2. Every Unclear requirement must have an exact quotation
   from the original request.

3. Evidence must be copied exactly, preserving the original
   wording and meaning.

4. Prefer the shortest meaningful exact substring that
   directly supports the individual requirement.

5. When a sentence contains multiple independent requirements,
   use separate evidence quotations for each requirement
   whenever possible.

6. Do not include unrelated neighbouring clauses merely
   because they appear in the same sentence.

7. For a contradiction or unresolved interaction between
   multiple statements, include the exact quotations needed
   to establish that relationship.

8. Missing requirements must have evidence set to null.

9. Never fabricate quotations or rewrite source evidence.


Return ONLY valid JSON. No Markdown or code fences.

Use exactly this structure:

{
  "requirements": [
    {
      "text": "One individual requirement or missing decision",
      "status": "Confirmed",
      "evidence": "Exact quotation from original request",
      "reason": "Short explanation"
    }
  ],
  "questions": [
    "A relevant clarification question"
  ]
}

Allowed statuses:
Confirmed, Unclear, Missing.

For Missing items, evidence must be null.

For Confirmed and Unclear items, evidence must be an exact
substring of the original request.
"""


# -----------------------------------------
# 2. VAGUE TERM DETECTION
# -----------------------------------------

VAGUE_TERMS = [
    "modern",
    "attractive",
    "user-friendly",
    "user friendly",
    "simple",
    "easy to use",
    "professional",
    "innovative",
    "high-quality",
    "high quality",
    "asap",
    "soon",
    "fast",
    "quickly",
    "beautiful",
    "affordable",
    "responsive",
    "premium",
    "short"
]


# Terms that automatically require clarification when
# they describe a subjective desired quality.

SUBJECTIVE_TERMS = [
    "modern",
    "attractive",
    "user-friendly",
    "user friendly",
    "simple",
    "easy to use",
    "professional",
    "innovative",
    "high-quality",
    "high quality",
    "beautiful",
    "premium",
    "affordable"
]


def find_vague_terms(sentence):
    """Identify vague expressions in source evidence."""

    sentence_lower = sentence.lower()

    return [
        term for term in VAGUE_TERMS
        if re.search(
            r"(?<!\w)" + re.escape(term) + r"(?!\w)",
            sentence_lower
        )
    ]


def requires_clarification(evidence):
    """
    Detect subjective requirements that should not be
    automatically accepted as fully defined.
    """

    if not isinstance(evidence, str):
        return False

    evidence_lower = evidence.lower()

    return any(
        re.search(
            r"(?<!\w)" + re.escape(term) + r"(?!\w)",
            evidence_lower
        )
        for term in SUBJECTIVE_TERMS
    )


# -----------------------------------------
# 3. JSON EXTRACTION
# -----------------------------------------

def extract_json(response_text):
    """Extract JSON even if the model adds code fences."""

    cleaned = response_text.strip()

    if cleaned.startswith("```"):

        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned
        )

        cleaned = re.sub(
            r"\s*```$",
            "",
            cleaned
        )

    return json.loads(cleaned)


# -----------------------------------------
# 4. REQUIREMENT VALIDATION
# -----------------------------------------

def validate_requirements(requirements, original_request):
    """
    Validate AI-generated requirements against the original request.

    Confirmed and Unclear items require exact source evidence.
    Missing items must not contain fabricated evidence.

    Subjective requirements are automatically moved from
    Confirmed to Unclear when their evidence contains
    explicitly subjective quality terms.
    """

    confirmed = []
    unclear = []
    missing = []
    rejected = []

    if not isinstance(requirements, list):
        raise ValueError("Requirements must be a list.")

    for item in requirements:

        if not isinstance(item, dict):
            continue

        text = str(item.get("text", "")).strip()

        status = item.get("status")

        evidence = item.get("evidence")

        reason = str(
            item.get("reason", "")
        ).strip()

        if not text:
            continue

        # Missing requirements must have no evidence.
        if status == "Missing":

            missing.append({
                "detail": text,
                "status": "Missing",
                "evidence": None,
                "reason": reason
            })

        # Confirmed and Unclear require exact evidence.
        elif status in ["Confirmed", "Unclear"]:

            if (
                isinstance(evidence, str)
                and evidence
                and evidence in original_request
            ):

                vague_terms = find_vague_terms(text)

                validated_item = {
                    "text": text,
                    "evidence": evidence,
                    "reason": reason,
                    "vague_terms": vague_terms
                }

                # Deterministic safeguard:
                # Subjective requirements cannot remain Confirmed.
                if (
                    status == "Confirmed"
                    and requires_clarification(text)
                ):

                    validated_item["reason"] = (
                        "The stated quality is subjective and "
                        "needs clarification before it can be "
                        "treated as a fully defined requirement."
                    )

                    unclear.append(validated_item)

                elif status == "Confirmed":

                    confirmed.append(validated_item)

                else:

                    unclear.append(validated_item)

            else:

                rejected.append({
                    "text": text,
                    "reason": (
                        "Evidence was not verified against "
                        "the original request."
                    )
                })

        else:

            rejected.append({
                "text": text,
                "reason": (
                    "Invalid classification returned by the AI."
                )
            })

    return confirmed, unclear, missing, rejected


# -----------------------------------------
# 5. QUESTION VALIDATION
# -----------------------------------------

def validate_questions(questions, unclear, missing):
    """
    Keep non-empty, unique questions generated for unresolved
    decisions.
    """

    if not isinstance(questions, list):
        return []

    if not unclear and not missing:
        return []

    validated_questions = []
    seen = set()

    for question in questions:

        if not isinstance(question, str):
            continue

        question = question.strip()

        if not question:
            continue

        normalized = question.casefold()

        if normalized in seen:
            continue

        seen.add(normalized)

        validated_questions.append(question)

    return validated_questions


# -----------------------------------------
# 6. MAIN ANALYSIS FUNCTION
# -----------------------------------------

def analyze_request(request):
    """Analyze a client request using AI and validate its evidence."""

    if not isinstance(request, str) or not request.strip():
        raise ValueError("Please enter a project request.")

    original_request = request.strip()

    try:

        response = client.responses.create(
            model=MODEL,
            instructions=ANALYSIS_INSTRUCTIONS,
            input=(
                "Analyze the following original client request.\n\n"
                "ORIGINAL REQUEST:\n"
                + original_request
            )
        )

        result = extract_json(response.output_text)

        requirements = result.get("requirements", [])

        questions = result.get("questions", [])

        if not isinstance(requirements, list):
            raise ValueError(
                "AI returned an invalid requirements structure."
            )

        (
            confirmed,
            unclear,
            missing,
            rejected
        ) = validate_requirements(
            requirements,
            original_request
        )

        questions = validate_questions(
            questions,
            unclear,
            missing
        )

        return {
            "confirmed": confirmed,
            "unclear": unclear,
            "missing": missing,
            "questions": questions,
            "rejected": rejected
        }

    except Exception as error:

        raise RuntimeError(
            f"BriefReady analysis failed: {error}"
        ) from error
