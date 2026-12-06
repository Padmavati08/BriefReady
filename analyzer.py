
import json
import re

from dotenv import load_dotenv
from adaption import Adaption

load_dotenv()

MODEL = "qwen3.5-397b"

client = Adaption()


ANALYSIS_INSTRUCTIONS = """
You are the requirement analysis engine for BriefReady.

Analyze ANY informal client project request, regardless of
industry, project type, technology or business domain.

Your goal is to produce an accurate, evidence-backed analysis.

CORE PRINCIPLES:

1. Extract individual, meaningful requirements.
2. Preserve the client's intended meaning.
3. Do not simply classify entire sentences when they
   contain multiple independent requirements.
4. Never invent project facts or client decisions.

CLASSIFICATION:

CONFIRMED:
A requirement explicitly stated by the client and sufficiently
clear in meaning.

UNCLEAR:
A requirement that is mentioned but is vague, ambiguous,
incomplete or genuinely contradictory.

MISSING:
A relevant project decision that is not provided and could
materially affect scope, deliverables, cost, schedule or success.


CONFIRMED CAPABILITIES AND IMPLEMENTATION DETAILS:

1. If the client explicitly states a capability, feature,
   constraint or deliverable and its meaning is clear,
   classify it as Confirmed.

2. Do not classify an explicitly stated requirement as
   Unclear merely because its implementation details
   have not been specified.

3. Separate the stated requirement from the decisions
   needed to implement it.

4. Example:
   "The application must work offline at all times."

   The offline capability is Confirmed.
   The specific offline operations and data synchronisation
   behaviour may be Unclear or Missing.

5. Example:
   "Users should access live data from our cloud server."

   Cloud data access is Confirmed.
   API availability, authentication and synchronisation
   details may be Unclear or Missing.

6. Example:
   "The first version should support Android only."

   Android support for the first version is Confirmed.
   Do not classify it as Unclear merely because later
   platform releases have not been fully defined.

CONTRADICTION HANDLING:

1. Check whether two statements genuinely conflict.
2. Do not label requirements contradictory merely because
   they describe different capabilities or release phases.
3. Requirements that can coexist under reasonable
   interpretations should remain Confirmed individually.
4. If two statements genuinely conflict, preserve both
   statements with their exact source quotations.
5. Classify only the affected decision as Unclear.
6. Do not silently choose one interpretation.
7. For potentially compatible release statements, clarify
   which release or delivery milestone each statement refers to.
8. Offline functionality and cloud access are not inherently
   contradictory. Identify synchronisation behaviour as a
   separate unresolved decision where necessary.

TEMPORAL AND SCOPE AMBIGUITY:

1. Distinguish a confirmed deadline from an unspecified
   calendar date.
2. Distinguish an initial release from the complete project.
3. If release phases or delivery dates are ambiguous,
   classify only the affected decision as Unclear.
4. Do not silently assume that a later phase is included
   or excluded.

TECHNICAL AMBIGUITY:

1. Identify important technical decisions that remain unclear.
2. Do not invent implementation details.
3. Distinguish a stated capability from the details needed
   to implement it.
4. Ask clarification questions when different interpretations
   could materially change the work.

MISSING INFORMATION:

1. Identify only important gaps relevant to this request.
2. Do not use a fixed checklist.
3. Do not list every imaginable project detail.
4. Do not repeat information already explicitly stated.
5. Do not turn optional suggestions into mandatory requirements.
6. Avoid assuming particular regulations, platforms,
   integrations or technologies without evidence.

EVIDENCE:

1. Every Confirmed requirement must have an exact quotation
   from the original request.
2. Every Unclear requirement must have an exact quotation
   from the original request.
3. Evidence must be copied exactly, including punctuation
   where present.
4. Missing requirements must have evidence set to null.
5. Never fabricate quotations.

CLARIFICATION QUESTIONS:

1. Generate questions only for actual Unclear and Missing items.
2. Every question must resolve a specific identified uncertainty
   or missing decision.
3. Do not introduce unrelated features or new project scope.
4. Do not ask questions already answered in the request.
5. Do not ask multiple independent questions in one question.
6. Prioritize decisions that materially affect scope, cost,
   dependencies or delivery.
7. Keep questions short, specific and understandable.
8. Avoid duplicate questions.
9. Do not ask for information merely because it is customary
   in a particular industry.

Return ONLY valid JSON. Do not use Markdown or code fences.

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


def find_vague_terms(sentence):
    """Identify common vague expressions for display only."""

    vague_terms = [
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

    sentence_lower = sentence.lower()

    return [
        term for term in vague_terms
        if re.search(
            r"(?<!\w)" + re.escape(term) + r"(?!\w)",
            sentence_lower
        )
    ]


def extract_json(response_text):
    """Extract JSON even if the model adds code fences."""

    cleaned = response_text.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)

        cleaned = re.sub(
            r"\s*```$",
            "",
            cleaned
        )

    return json.loads(cleaned)


def validate_requirements(requirements, original_request):
    """
    Validate AI-generated requirements against the original request.

    Confirmed and Unclear items require exact source evidence.
    Missing items must not contain fabricated evidence.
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

        if status == "Missing":

            missing.append({
                "detail": text,
                "status": "Missing",
                "evidence": None,
                "reason": reason
            })

        elif status in ["Confirmed", "Unclear"]:

            if (
                isinstance(evidence, str)
                and evidence
                and evidence in original_request
            ):

                validated_item = {
                    "text": text,
                    "evidence": evidence,
                    "reason": reason,
                    "vague_terms": find_vague_terms(evidence)
                }

                if status == "Confirmed":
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


def validate_questions(questions, unclear, missing):
    """
    Keep non-empty questions generated for unresolved decisions.

    This does not independently prove semantic relevance;
    the analysis instructions constrain question generation.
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
