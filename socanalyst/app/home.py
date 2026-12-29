import streamlit as st

from socanalyst.app.network_diagram import rag_overview

REASONS = [
    ("Logs are hard to read", "A server writes thousands of lines a day. The few that show an attack look much like "
                              "the rest."),
    ("Small teams have no analyst", "A school, clinic or shop rarely has anyone whose job is to watch the logs."),
    ("Alerts alone do not help", "A tool that says “T1110 detected” leaves you to work out what that means and what "
                                 "to do."),
]
STEPS = [
    ("Upload", ":material/upload_file:", "Give it a web access log or a Linux login log."),
    ("Detect", ":material/search:", "Eleven fixed rules look for known attacks, such as password guessing and SQL "
                                    "injection."),
    ("Connect", ":material/hub:", "Alerts from the same attacker become one incident with a severity."),
    ("Explain", ":material/psychology:", "The AI looks up security references and explains the incident in plain "
                                         "language."),
    ("Respond", ":material/verified_user:", "You get recommended actions. Nothing is blocked until you approve and "
                                            "apply it."),
]
LIMITS = """
- It reads nginx and Apache access logs and Linux login logs only. Other formats need their own parser.
- The rules find known attack patterns. A new kind of attack, or a very slow one, can be missed.
- The AI can be wrong. Its answers are checked against the rules and references, and a person decides.
- It does not block anything itself, because a wrong automatic block could lock out real users.
- Results are not saved after you close the page, and there are no user accounts yet.
"""


class HomePage:
    """Explains what the project is, why it exists and how it works."""

    def __init__(self, logs_page) -> None:
        self._logs_page = logs_page

    def render(self) -> None:
        with st.container(key="hero"):
            st.title("Find the attack hidden in your server logs", anchor=False)
            st.markdown("Upload a log file. AI SOC Analyst finds the attacks in it, explains them in plain language "
                        "and tells you what to do next.")
            if st.button("Check your logs", type="primary", icon=":material/upload_file:"):
                st.switch_page(self._logs_page)

        st.header("Why it exists", anchor=False)
        for column, (title, text) in zip(st.columns(len(REASONS), gap="large"), REASONS, strict=True):
            column.markdown(f"**{title}**\n\n{text}")

        st.header("How it works", anchor=False)
        for number, (column, (title, icon, text)) in enumerate(
            zip(st.columns(len(STEPS)), STEPS, strict=True), start=1
        ):
            with column.container(border=True, height="stretch"):
                st.markdown(f":primary[{icon}] **{number}. {title}**\n\n{text}")

        st.header("The RAG network behind each explanation", anchor=False)
        st.markdown(
            "RAG means retrieval-augmented generation: the AI does not answer from memory alone. Each alert is used to "
            "search a ChromaDB vector database, and the passages found are given to the AI model with the alert. "
            "Every reference in the answer must come from those passages."
        )
        st.image(rag_overview().svg(), width="stretch",
                 alt="Alerts search ATT&CK, OWASP and playbook passages, which the AI model turns into an answer.")

        st.header("What it cannot do yet", anchor=False)
        st.markdown(LIMITS)
