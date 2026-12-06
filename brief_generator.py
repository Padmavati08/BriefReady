
import json
import re

from dotenv import load_dotenv
from adaption import Adaption

load_dotenv()

client = Adaption()
MODEL = "qwen3.5-397b"


def extract_json(raw):
    raw = raw.strip()

    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        raw = raw.rsplit("```", 1)[0].strip()

    return json.loads(raw)


# -----------------------------------------
# REQUIREMENT TYPE DETECTION
# -----------------------------------------

def matches_any(text, patterns):
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def is_timeline_requirement(text):
    patterns = [
        r"\b(before|by|until|within|no later than)\b",
        r"\b(deadline|timeline|due date|delivery date|completion date)\b",
        r"\b(ready|complete|completed|finish|finished|deliver|delivered)\b.{0,60}\b(by|before|until|within)\b",
        r"\b(within|in)\s+\d+\s+(day|week|month|year)s?\b",
        r"\b(next|this)\s+(day|week|month|year)\b",
    ]

    return matches_any(text, patterns)


def is_budget_requirement(text):
    patterns = [
        r"\bbudget\b",
        r"\bcost limit\b",
        r"\bprice limit\b",
        r"\bnot more than\s*[₹$€£]",
        r"\b(up to|under|below|maximum of|maximum budget)\s*[₹$€£]",
        r"[₹$€£]\s*[\d,]+",
    ]

    return matches_any(text, patterns)


def is_platform_constraint(text):
    patterns = [
        r"\b(android|ios|iphone|ipad)\s+only\b",
        r"\bonly\s+(android|ios|iphone|ipad)\b",
        r"\b(android|ios)\s+and\s+(android|ios)\s+only\b",
        r"\b(web|desktop|mobile)\s+only\b",
        r"\bonly\s+(web|desktop|mobile)\b",
    ]

    return matches_any(text, patterns)


# -----------------------------------------
# CHECKLIST GENERATION
# -----------------------------------------

def generate_checklist(confirmed):

    if not confirmed:
        return []

    source_items = [
        {
            "source_index": index,
            "requirement": item["text"],
            "evidence": item["evidence"]
        }
        for index, item in enumerate(confirmed)
    ]

    instructions = """
You are BriefReady's checklist generation engine.

Convert each confirmed requirement into one concise,
action-oriented checklist label.

Rules:
1. Process every supplied requirement exactly once.
2. Do not invent tasks or features.
3. Do not expand project scope.
4. Preserve the original meaning.
5. Use action verbs where appropriate.
6. Do not turn deadlines, budgets, restrictions or
   other constraints into work tasks.
7. Preserve source_index and evidence exactly.
8. Do not combine requirements.
9. If unsure, use the original requirement wording.

Return ONLY valid JSON:

{
  "checklist": [
    {
      "source_index": 0,
      "item": "Action-oriented task",
      "evidence": "Exact original evidence"
    }
  ]
}
"""

    try:
        response = client.responses.create(
            model=MODEL,
            instructions=instructions,
            input=json.dumps(
                {"requirements": source_items},
                ensure_ascii=False
            )
        )

        result = extract_json(response.output_text)
        proposed_items = result.get("checklist", [])

        validated = {}

        for proposed in proposed_items:

            if not isinstance(proposed, dict):
                continue

            index = proposed.get("source_index")

            if not isinstance(index, int):
                continue

            if index < 0 or index >= len(confirmed):
                continue

            original = confirmed[index]

            if proposed.get("evidence") != original["evidence"]:
                continue

            label = proposed.get("item")

            if not isinstance(label, str) or not label.strip():
                continue

            validated[index] = label.strip()

        checklist = []

        for index, original in enumerate(confirmed):

            checklist.append({
                "item": validated.get(index, original["text"]),
                "source_requirement": original["text"],
                "evidence": original["evidence"],
                "status": "Confirmed"
            })

        return checklist

    except Exception:

        return [
            {
                "item": item["text"],
                "source_requirement": item["text"],
                "evidence": item["evidence"],
                "status": "Confirmed"
            }
            for item in confirmed
        ]


# -----------------------------------------
# QUESTION PRIORITY AND EXPLANATIONS
# -----------------------------------------

def apply_priority_guard(question, priority):

    text = question.lower()

    high_priority_patterns = [
        r"\bdeadline\b",
        r"\bdue date\b",
        r"\bby when\b",
        r"\bbefore\b",
        r"\bno later than\b",
        r"\blaunch\b",
        r"\bdelivery date\b",
        r"\btimeline\b",
        r"\bbudget\b",
        r"\bcost\b",
        r"\bprice\b",
        r"\bscope\b",
        r"\bsecurity\b",
        r"\bprivacy\b",
        r"\baccess control\b",
        r"\bdependency\b",
        r"\bdependencies\b",
        r"\bintegration\b",
        r"\bplatform\b",
        r"\boffline\b",
        r"\bapi\b",
        r"\bcloud server\b",
    ]

    medium_priority_patterns = [
        r"\busability\b",
        r"\beasy to use\b",
        r"\buser friendly\b",
        r"\bdesign\b",
        r"\bappearance\b",
        r"\blayout\b",
        r"\bstyle\b",
        r"\bpreference\b",
        r"\bformat\b",
        r"\bduration\b",
        r"\bvisual reference\b",
        r"\bbrand guideline\b",
    ]

    if matches_any(text, high_priority_patterns):
        return "High"

    if matches_any(text, medium_priority_patterns):
        if priority == "Low":
            return "Medium"

    if priority not in ["High", "Medium", "Low"]:
        return "Medium"

    return priority


def explain_question(question):

    text = question.lower()

    explanations = [
        (
            [r"\bbudget\b", r"\ballocated amount\b", r"\bspend\b"],
            "The available budget determines which project options "
            "and production or development resources are feasible."
        ),
        (
            [r"\bdeadline\b", r"\bdue date\b", r"\bby when\b",
             r"\bdelivery date\b", r"\blaunch date\b"],
            "The confirmed date is needed to plan the work and "
            "check whether the requested delivery is feasible."
        ),
        (
            [r"\bandroid\b", r"\bios\b", r"\bplatform\b",
             r"\bwhere will.*published\b", r"\bdistribution channel\b"],
            "The target platform or channel affects technical "
            "requirements, formats and delivery scope."
        ),
        (
            [r"\boffline\b", r"\bsynchroni[sz]", r"\binternet\b",
             r"\bconnectivity\b", r"\blive data\b"],
            "This defines how the product should behave when "
            "connectivity is unavailable and restored."
        ),
        (
            [r"\bapi\b", r"\bcloud server\b", r"\bserver\b",
             r"\bdocumentation\b"],
            "The availability and documentation of the existing "
            "service determine the integration work required."
        ),
        (
            [r"\bfeature\b", r"\bfunctionality\b", r"\bfunctions\b",
             r"\bwhat should.*do\b"],
            "These details establish the actual work and functional "
            "scope of the project."
        ),
        (
            [r"\bfootage\b", r"\bassets\b", r"\blogos?\b",
             r"\bexisting material\b"],
            "Asset availability determines what must be created "
            "and what can be reused."
        ),
        (
            [r"\bduration\b", r"\bhow long\b", r"\bshort\b"],
            "The duration affects the amount of content, scripting "
            "and production effort."
        ),
        (
            [r"\bpremium\b", r"\bvisual reference\b", r"\bbrand guideline\b",
             r"\bstyle\b", r"\bappearance\b"],
            "A shared visual direction helps prevent mismatched "
            "creative expectations and revisions."
        ),
        (
            [r"\bintegration\b", r"\bexisting system\b",
             r"\bthird.party\b"],
            "Integration requirements affect technical dependencies "
            "and the amount of work involved."
        ),
        (
            [r"\bsecurity\b", r"\bprivacy\b", r"\bcompliance\b",
             r"\bregulation\b"],
            "The applicable requirements must be identified before "
            "security and compliance decisions can be made."
        ),
        (
            [r"\buser\b", r"\btarget audience\b", r"\bcustomer\b"],
            "Understanding the intended users helps define the "
            "appropriate experience and project requirements."
        ),
    ]

    for patterns, reason in explanations:
        if matches_any(text, patterns):
            return reason

    return (
        "Clarifying this detail helps establish the project "
        "requirements before the brief is approved."
    )


# -----------------------------------------
# PROJECT OUTPUT GENERATION
# -----------------------------------------

def generate_project_outputs(original_request, analysis):

    confirmed = analysis.get("confirmed", [])
    unclear = analysis.get("unclear", [])
    missing = analysis.get("missing", [])
    existing_questions = analysis.get("questions", [])

    # -----------------------------------------
    # 1. BUILD PROJECT BRIEF
    # -----------------------------------------

    brief_sections = [
        "# PROJECT BRIEF",
        "\n## 1. Project Overview\n"
        "This brief is based on the client's original request "
        "and validated requirement analysis.",
        "\n## 2. Original Client Request\n",
        original_request,
        "\n## 3. Confirmed Requirements"
    ]

    if confirmed:
        for index, item in enumerate(confirmed, start=1):
            brief_sections.append(
                f"\n{index}. {item['text']}\n"
                f"Source evidence: \"{item['evidence']}\""
            )
    else:
        brief_sections.append("\nTo be confirmed.")

    brief_sections.append("\n## 4. Unresolved Decisions")

    if unclear:
        brief_sections.append("\n### Unclear Requirements")

        for item in unclear:
            brief_sections.append(
                f"\n- {item['text']}\n"
                "Status: To be confirmed\n"
                f"Source evidence: \"{item['evidence']}\""
            )

    if missing:
        brief_sections.append("\n### Missing Information")

        for item in missing:
            brief_sections.append(
                f"\n- {item['detail']}\n"
                "Status: To be confirmed\n"
                "Source evidence: Not provided"
            )

    if not unclear and not missing:
        brief_sections.append("\nNo unresolved decisions identified.")

    brief_sections.append(
        "\n## 5. Project Scope\n"
        "The confirmed scope consists only of the requirements "
        "listed in Section 3. Additional features or deliverables "
        "require client confirmation."
    )

    # -----------------------------------------
    # 2. TIMELINE
    # -----------------------------------------

    brief_sections.append("\n## 6. Timeline")

    timeline_items = []

    for item in confirmed:
        if is_timeline_requirement(item["text"]):
            timeline_items.append((item, "Confirmed"))

    for item in unclear:
        if is_timeline_requirement(item["text"]):
            timeline_items.append((item, "To be confirmed"))

    if timeline_items:

        for item, status in timeline_items:
            brief_sections.append(
                f"\n- {item['text']}\n"
                f"Status: {status}\n"
                f"Source evidence: \"{item['evidence']}\""
            )

    else:
        brief_sections.append(
            "\nNo explicit timeline conditions were identified."
        )

    brief_sections.append(
        "\nExact dates and unresolved scheduling details "
        "must be confirmed with the client."
    )

    # -----------------------------------------
    # 3. BUDGET
    # -----------------------------------------

    brief_sections.append("\n## 7. Budget")

    confirmed_budgets = [
        item for item in confirmed
        if is_budget_requirement(item["text"])
    ]

    unclear_budgets = [
        item for item in unclear
        if is_budget_requirement(item["text"])
    ]

    missing_budgets = [
        item for item in missing
        if matches_any(
            item.get("detail", ""),
            [r"\bbudget\b", r"\bcost\b", r"\bprice\b"]
        )
    ]

    if confirmed_budgets:

        for item in confirmed_budgets:
            brief_sections.append(
                f"\n- {item['text']}\n"
                "Status: Confirmed\n"
                f"Source evidence: \"{item['evidence']}\""
            )

    elif unclear_budgets:

        for item in unclear_budgets:
            brief_sections.append(
                f"\n- {item['text']}\n"
                "Status: To be confirmed\n"
                f"Source evidence: \"{item['evidence']}\""
            )

    elif missing_budgets:
        brief_sections.append(
            "\nTo be confirmed. The budget has been identified "
            "as missing information."
        )

    else:
        brief_sections.append(
            "\nTo be confirmed. No budget was specified in "
            "the client's request."
        )

    # -----------------------------------------
    # 4. ACCEPTANCE CRITERIA
    # -----------------------------------------

    brief_sections.append(
        "\n## 8. Acceptance Criteria\n"
        "Acceptance criteria must be agreed upon with the client. "
        "No unprovided performance targets or success metrics "
        "have been assumed."
    )

    brief = "\n".join(brief_sections)

    # -----------------------------------------
    # 5. TRACEABLE CHECKLIST
    # -----------------------------------------

    checklist_requirements = [
        item for item in confirmed
        if not is_timeline_requirement(item["text"])
        and not is_budget_requirement(item["text"])
        and not is_platform_constraint(item["text"])
    ]

    checklist = generate_checklist(checklist_requirements)

    # -----------------------------------------
    # 6. PRIORITISED CLIENT QUESTIONS
    # -----------------------------------------

    valid_questions = [
        question.strip()
        for question in existing_questions
        if isinstance(question, str) and question.strip()
    ]

    questions = []

    if valid_questions:

        instructions = """
You are BriefReady's clarification question prioritisation engine.

Prioritise only the supplied questions.

Rules:
1. Do not invent or remove questions.
2. Preserve every question exactly.
3. Use High, Medium or Low priority.
4. Consider impact on project scope, cost, security,
   dependencies, user experience and schedule.
5. Give a specific, concise reason for each question.
6. Do not use generic explanations that could apply
   to every question.
7. Do not claim a risk or dependency that the question
   does not relate to.

Return ONLY valid JSON:

{
  "questions": [
    {
      "question": "Exact original question",
      "priority": "High",
      "reason": "Specific reason"
    }
  ]
}
"""

        try:
            response = client.responses.create(
                model=MODEL,
                instructions=instructions,
                input=json.dumps(
                    {"questions": valid_questions},
                    ensure_ascii=False
                )
            )

            result = extract_json(response.output_text)
            proposed_questions = result.get("questions", [])

            priority_map = {}

            for item in proposed_questions:

                if not isinstance(item, dict):
                    continue

                question = item.get("question")

                if question not in valid_questions:
                    continue

                priority_map[question] = item.get("priority", "Medium")

            for question in valid_questions:

                priority = apply_priority_guard(
                    question,
                    priority_map.get(question, "Medium")
                )

                questions.append({
                    "question": question,
                    "priority": priority,
                    "reason": explain_question(question)
                })

        except Exception:

            for question in valid_questions:

                priority = apply_priority_guard(
                    question,
                    "Medium"
                )

                questions.append({
                    "question": question,
                    "priority": priority,
                    "reason": explain_question(question)
                })

    return {
        "brief": brief,
        "checklist": checklist,
        "questions": questions
    }
