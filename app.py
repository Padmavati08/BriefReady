
import os
import streamlit as st

# -----------------------------------------
# 1. API CONFIGURATION
# -----------------------------------------

try:
    if "ADAPTION_API_KEY" in st.secrets:
        os.environ["ADAPTION_API_KEY"] = st.secrets["ADAPTION_API_KEY"]
except Exception:
    pass

from analyzer import analyze_request
from brief_generator import generate_project_outputs


# -----------------------------------------
# 2. PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide"
)

st.title("📋 BriefReady")

st.subheader(
    "Turn unclear project requests into clear, actionable briefs."
)

st.write(
    "Paste your client's request to identify confirmed, "
    "unclear and missing requirements."
)


# -----------------------------------------
# 3. SESSION STATE
# -----------------------------------------

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "analyzed_request" not in st.session_state:
    st.session_state.analyzed_request = None

if "generated_outputs" not in st.session_state:
    st.session_state.generated_outputs = None


def clear_checklist_state():
    keys_to_delete = [
        key for key in st.session_state.keys()
        if key.startswith("checklist_done_")
        or key.startswith("checklist_edit_")
    ]

    for key in keys_to_delete:
        del st.session_state[key]


# -----------------------------------------
# 4. CLIENT REQUEST INPUT
# -----------------------------------------

st.divider()

request = st.text_area(
    "Client's original request",
    height=220,
    placeholder="Paste a project request here...",
    key="client_request"
)


# -----------------------------------------
# 5. ANALYSE REQUEST
# -----------------------------------------

if st.button("Analyse Project Request", type="primary"):

    if not request.strip():
        st.warning("Please paste a project request first.")

    else:
        try:
            with st.spinner("Analysing your project request..."):

                result = analyze_request(request)

            st.session_state.analysis = result
            st.session_state.analyzed_request = request
            st.session_state.generated_outputs = None

            clear_checklist_state()

            if "edited_brief" in st.session_state:
                del st.session_state["edited_brief"]

            st.success("Analysis completed!")

        except Exception as error:
            st.error(f"Analysis failed: {error}")


# -----------------------------------------
# 6. DISPLAY REQUIREMENT ANALYSIS
# -----------------------------------------

analysis = st.session_state.analysis

if analysis:

    if request != st.session_state.analyzed_request:
        st.warning(
            "Your request has changed. Analyse it again "
            "before generating project documents."
        )

    st.divider()
    st.header("Requirement Analysis")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Confirmed",
        len(analysis.get("confirmed", []))
    )

    col2.metric(
        "Unclear",
        len(analysis.get("unclear", []))
    )

    col3.metric(
        "Missing",
        len(analysis.get("missing", []))
    )

    with st.expander("✅ Confirmed Requirements", expanded=True):

        for item in analysis.get("confirmed", []):
            st.write("• " + item["text"])

            st.caption(
                "Source: " + str(item.get("evidence", ""))
            )

    with st.expander("⚠️ Unclear Requirements", expanded=True):

        for item in analysis.get("unclear", []):
            st.write("• " + item["text"])

            vague_terms = item.get("vague_terms", [])

            if vague_terms:
                st.caption(
                    "Vague terms: " + ", ".join(vague_terms)
                )

            st.caption(
                "Source: " + str(item.get("evidence", ""))
            )

    with st.expander("❓ Missing Information", expanded=True):

        for item in analysis.get("missing", []):
            st.write("• " + item["detail"])

    rejected = analysis.get("rejected", [])

    if rejected:
        with st.expander("🚫 Rejected or Unverified AI Claims"):
            for item in rejected:
                st.write(item)


    # -----------------------------------------
    # 7. GENERATE PROJECT DOCUMENTS
    # -----------------------------------------

    st.divider()

    if request == st.session_state.analyzed_request:

        st.header("Generate Your Project Brief")

        if st.button(
            "Generate Brief, Checklist and Questions",
            type="primary"
        ):

            try:
                with st.spinner("Generating project documents..."):

                    outputs = generate_project_outputs(
                        st.session_state.analyzed_request,
                        analysis
                    )

                st.session_state.generated_outputs = outputs

                clear_checklist_state()

                st.session_state["edited_brief"] = outputs["brief"]

                st.success("Project documents generated!")

            except Exception as error:
                st.error(
                    f"Document generation failed: {error}"
                )


# -----------------------------------------
# 8. DISPLAY GENERATED DOCUMENTS
# -----------------------------------------

outputs = st.session_state.generated_outputs

if outputs:

    st.divider()
    st.header("📝 Editable Project Brief")

    st.write(
        "Review and edit the generated brief before sharing it."
    )

    edited_brief = st.text_area(
        "Project Brief",
        height=450,
        key="edited_brief"
    )

    st.download_button(
        "Download Project Brief",
        data=edited_brief,
        file_name="BriefReady_Project_Brief.txt",
        mime="text/plain"
    )


    # -----------------------------------------
    # 9. INTERACTIVE DELIVERABLES CHECKLIST
    # -----------------------------------------

    st.divider()
    st.header("📋 Interactive Deliverables Checklist")

    st.write(
        "Edit task descriptions and mark each confirmed "
        "task as completed."
    )

    checklist = outputs.get("checklist", [])

    if checklist:

        # Calculate progress from the actual checkbox states.
        total_count = len(checklist)
        completed_count = 0

        for index in range(total_count):

            done_key = f"checklist_done_{index}"

            if done_key not in st.session_state:
                st.session_state[done_key] = False

            if st.session_state.get(done_key, False):
                completed_count += 1

        for index, item in enumerate(checklist):

            done_key = f"checklist_done_{index}"
            edit_key = f"checklist_edit_{index}"

            if edit_key not in st.session_state:
                st.session_state[edit_key] = item["item"]

            col1, col2 = st.columns([1, 5])

            with col1:
                st.checkbox(
                    "Completed",
                    key=done_key
                )

            with col2:
                st.text_input(
                    f"Task {index + 1}",
                    key=edit_key
                )

            st.caption(
                "Status: " + item.get("status", "Confirmed")
            )

            st.caption(
                "Original requirement: "
                + item.get(
                    "source_requirement",
                    item["item"]
                )
            )

            st.caption(
                "Source evidence: "
                + item.get("evidence", "Not provided")
            )

            st.divider()

        # Recalculate after checkbox interactions.
        completed_count = sum(
            1
            for index in range(total_count)
            if st.session_state.get(
                f"checklist_done_{index}", False
            )
        )

        st.subheader("Checklist Progress")

        progress = (
            completed_count / total_count
            if total_count > 0
            else 0
        )

        st.progress(progress)

        st.write(
            f"**{completed_count} of {total_count} tasks completed**"
        )

        # -----------------------------------------
        # DOWNLOAD UPDATED CHECKLIST
        # -----------------------------------------

        checklist_lines = [
            "BRIEFREADY - DELIVERABLES CHECKLIST",
            ""
        ]

        for index, item in enumerate(checklist):

            done = st.session_state.get(
                f"checklist_done_{index}", False
            )

            edited_task = st.session_state.get(
                f"checklist_edit_{index}",
                item["item"]
            )

            checkbox_symbol = "[x]" if done else "[ ]"

            checklist_lines.append(
                f"{checkbox_symbol} {edited_task}"
            )

            checklist_lines.append(
                "Status: " + item.get("status", "Confirmed")
            )

            checklist_lines.append(
                "Original requirement: "
                + item.get(
                    "source_requirement",
                    item["item"]
                )
            )

            checklist_lines.append(
                "Source evidence: "
                + item.get("evidence", "Not provided")
            )

            checklist_lines.append("")

        downloadable_checklist = "\n".join(checklist_lines)

        st.download_button(
            "Download Updated Checklist",
            data=downloadable_checklist,
            file_name="BriefReady_Checklist.txt",
            mime="text/plain"
        )

    else:
        st.info(
            "No confirmed checklist tasks are available yet."
        )


    # -----------------------------------------
    # 10. PRIORITISED CLIENT QUESTIONS
    # -----------------------------------------

    st.divider()
    st.header("💬 Prioritised Client Questions")

    questions = outputs.get("questions", [])

    if questions:

        for index, item in enumerate(questions, start=1):

            st.markdown(
                f"**{index}. [{item['priority']}] "
                f"{item['question']}**"
            )

            st.caption(item.get("reason", ""))

    else:
        st.info("No clarification questions were generated.")

    # Download questions.

    question_lines = [
        "BRIEFREADY - CLIENT CLARIFICATION QUESTIONS",
        ""
    ]

    for index, item in enumerate(questions, start=1):

        question_lines.append(
            f"{index}. [{item['priority']}] {item['question']}"
        )

        question_lines.append(
            "Reason: " + item.get("reason", "")
        )

        question_lines.append("")

    st.download_button(
        "Download Client Questions",
        data="\n".join(question_lines),
        file_name="BriefReady_Client_Questions.txt",
        mime="text/plain"
    )


# -----------------------------------------
# 11. FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "BriefReady | Evidence-first requirement clarification"
)
