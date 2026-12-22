import hashlib
import os

import altair as alt
import streamlit as st
from dotenv import load_dotenv

from socanalyst.analyzer import AnalysisError, IncidentAnalyst, IncidentReport, PromptBuilder
from socanalyst.app.report import MarkdownReport
from socanalyst.app.views import TriageView, escape_markdown, safe_markdown, severity_label
from socanalyst.chat import LogChat, LogTools
from socanalyst.config import PROJECT_ROOT, Settings
from socanalyst.guard import BLOCK_IP, FORMATS, BlockPlanner, RuleExporter
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.knowledge import KnowledgeBase
from socanalyst.llm import LlmError, ModelChoice
from socanalyst.models import Incident, Severity
from socanalyst.pipeline import TriagePipeline, TriageResult
from socanalyst.privacy import Redactor

SAMPLES_DIR = os.path.join(PROJECT_ROOT, "samples")
UPLOAD = "Upload a log file"
VERDICTS = {"true_positive": "Real attack", "false_positive": "False alarm", "needs_review": "Needs review"}
PRIORITY_ICONS = {"immediate": "🔴 Now", "soon": "🟠 Soon", "later": "🔵 Later"}


@st.cache_data(show_spinner="Reading the log...", max_entries=5)
def run_triage(content: bytes) -> TriageResult:
    return TriagePipeline().run_lines(content.decode("utf-8-sig", errors="replace").splitlines())


@st.cache_resource(show_spinner="Loading the security knowledge base...")
def load_analyst(provider: str, model: str) -> IncidentAnalyst:
    # Keyed by provider and model only, so the API key never becomes part of a cache key.
    settings = Settings.from_environment()
    choice = settings.ai.find(provider)
    knowledge = KnowledgeBase.open(settings.chroma_dir)
    knowledge.ensure_built(settings.knowledge_dir)
    return IncidentAnalyst(knowledge, choice.create(), PromptBuilder(Redactor()))


@st.cache_resource
def load_reputation(folder: str) -> IpReputationChecker:
    return IpReputationChecker(ThreatIntel.load(folder))


class Dashboard:
    """The Streamlit page: pick a log, see its incidents, and ask the AI analyst about one."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._redactor = Redactor()
        self._reputation = load_reputation(settings.threat_intel_dir)
        self._choice: ModelChoice | None = settings.ai.default()

    def render(self) -> None:
        st.set_page_config(page_title="AI SOC Analyst", page_icon="🛡️", layout="wide")
        st.title("🛡️ AI SOC Analyst")
        st.caption("Turns raw web and Linux login logs into a short list of explained, prioritised incidents.")

        source, content = self._sidebar()
        if content is None:
            st.info("Choose a sample or upload a log file in the sidebar to start.")
            return

        result = run_triage(content)
        view = TriageView(result, self._redactor)
        digest = hashlib.sha256(content).hexdigest()[:16]
        self._metrics(view)
        incidents_tab, chat_tab, guard_tab = st.tabs(["🚨 Incidents", "💬 Ask the log", "🛡️ Guard mode"])
        with incidents_tab:
            self._incidents(source, result, view, digest)
        with chat_tab:
            self._chat(result, digest)
        with guard_tab:
            self._guard(result)

    def _incidents(self, source: str, result: TriageResult, view: TriageView, digest: str) -> None:
        if not result.incidents:
            st.success("No attacks found in this log.")
            return

        self._incident_overview(view)
        analyses = st.session_state.setdefault("analyses", {}).setdefault(digest, {})
        incident = self._incident_picker(result.incidents)
        self._incident_detail(view, incident)
        self._ai_panel(incident, result, analyses)
        st.download_button(
            "Download incident report (Markdown)",
            MarkdownReport().build(source, result, analyses),
            file_name="incident_report.md",
            mime="text/markdown",
        )

    def _sidebar(self) -> tuple[str, bytes | None]:
        with st.sidebar:
            st.header("Log source")
            samples = sorted(name for name in os.listdir(SAMPLES_DIR) if name.endswith(".log"))
            choice = st.radio("Source", [*samples, UPLOAD], label_visibility="collapsed")
            content: bytes | None = None
            if choice == UPLOAD:
                upload = st.file_uploader("Web access log or Linux auth.log", type=["log", "txt"])
                if upload:
                    choice, content = upload.name, upload.getvalue()
            else:
                with open(os.path.join(SAMPLES_DIR, choice), "rb") as file:
                    content = file.read()

            st.divider()
            st.header("AI analyst")
            self._choice = self._pick_model()
            st.caption("Logs stay on this computer. Only the redacted lines of an incident you analyse are sent.")
        return choice, content

    def _pick_model(self) -> ModelChoice | None:
        catalog = self._settings.ai
        if not catalog.enabled:
            st.warning("Off: add GEMINI_API_KEY, GROQ_API_KEY, OPENAI_API_KEY or ANTHROPIC_API_KEY to the .env "
                       "file to turn it on (see SETUP.md).")
            return None
        names = [choice.name for choice in catalog.choices]
        picked = st.selectbox("Model", names, index=names.index(catalog.default().name),
                              format_func=lambda name: catalog.find(name).label)
        return catalog.find(picked)

    @staticmethod
    def _metrics(view: TriageView) -> None:
        summary = view.summary()
        columns = st.columns(5)
        columns[0].metric("Log events", summary.events)
        columns[1].metric("Unreadable lines", summary.skipped_lines)
        columns[2].metric("Alerts", summary.alerts)
        columns[3].metric("Incidents", summary.incidents)
        columns[4].metric("Critical", summary.critical)

    @staticmethod
    def _incident_overview(view: TriageView) -> None:
        st.subheader("Incidents, most severe first")
        st.dataframe(view.incident_rows(), hide_index=True, width="stretch")
        with st.expander("Alerts by attack stage", expanded=True):
            st.altair_chart(Dashboard._stage_chart(view.tactic_counts()), width="stretch")

    @staticmethod
    def _stage_chart(counts: dict[str, int]) -> alt.Chart:
        rows = [{"Stage": stage, "Alerts": count} for stage, count in counts.items()]
        return (
            alt.Chart(alt.Data(values=rows), height=40 + 28 * len(rows))
            .mark_bar(color="#4f8cff")
            .encode(
                x=alt.X("Alerts:Q", axis=alt.Axis(tickMinStep=1)),
                y=alt.Y("Stage:N", sort=list(counts), title=None),
                tooltip=["Stage:N", "Alerts:Q"],
            )
        )

    @staticmethod
    def _incident_picker(incidents: list[Incident]) -> Incident:
        st.divider()
        labels = {f"{i.incident_id} · {severity_label(i.severity)} · {i.title}": i for i in incidents}
        return labels[st.selectbox("Open an incident", list(labels))]

    def _incident_detail(self, view: TriageView, incident: Incident) -> None:
        source = ", ".join(incident.src_ips) or "user " + ", ".join(incident.users)
        st.subheader(f"{incident.incident_id} · {escape_markdown(source)}")
        st.markdown(f"**Severity:** {severity_label(incident.severity)}")
        st.markdown("**Attack stages:** " + " → ".join(f"`{tactic}`" for tactic in incident.tactics))
        for ip in incident.src_ips:
            reputation = self._reputation.check(ip)
            lists = ", ".join(reputation.lists)
            if reputation.listed:
                st.warning(f"Threat intel: {ip} is on the blocklist(s) {escape_markdown(lists)}.", icon="🚩")
            else:
                st.caption(f"Threat intel: {ip} is a {reputation.category} address and is on no local blocklist.")
        st.dataframe(view.alert_rows(incident), hide_index=True, width="stretch")
        with st.expander("Log evidence (secrets redacted)"):
            st.code(view.evidence(incident), language=None)

    def _ai_panel(self, incident: Incident, result: TriageResult, analyses: dict[str, IncidentReport]) -> None:
        st.subheader("🤖 AI analysis")
        if self._choice is None:
            st.info("The AI analyst is off. The rule findings above are complete without it.")
            return

        if st.button(f"Analyse {incident.incident_id} with AI", type="primary"):
            analyst = load_analyst(self._choice.name, self._choice.model)
            try:
                with st.spinner("The AI analyst is reading the incident..."):
                    analyses[incident.incident_id] = analyst.analyse(incident, result.events)
            except (AnalysisError, LlmError) as error:
                st.error(f"AI analysis unavailable: {error}")

        report = analyses.get(incident.incident_id)
        if report:
            self._show_report(report)

    @staticmethod
    def _show_report(report: IncidentReport) -> None:
        a = report.assessment
        columns = st.columns(3)
        columns[0].metric("Verdict", VERDICTS[a.verdict])
        columns[1].metric("AI severity", a.severity.title())
        columns[2].metric("Confidence", f"{a.confidence:.0%}")
        st.markdown(escape_markdown(a.summary))

        st.markdown("**What the attacker did**")
        for note in a.techniques:
            st.markdown(f"- **{note.technique}**: {escape_markdown(note.explanation)} _({note.reference})_")

        st.markdown("**Recommended actions** (a person approves each one before it is taken)")
        for x in a.actions:
            st.markdown(f"- **{PRIORITY_ICONS[x.priority]}**: {escape_markdown(x.action)} _({x.reference})_")
        with st.expander("References used"):
            for passage in report.passages:
                st.markdown(f"**{passage.reference}**: {passage.title} ([source]({passage.url}))")


    def _chat(self, result: TriageResult, digest: str) -> None:
        if self._choice is None:
            st.info("Chat needs the AI analyst. Add an AI provider key to the .env file (see SETUP.md).")
            return

        st.caption(
            "Ask about this log in plain language, for example: Which IP failed to log in most often? "
            "What did 203.0.113.7 do? Did anyone log in after failed attempts?"
        )
        key = f"{digest}:{self._choice.name}"
        state = st.session_state.setdefault("chats", {}).setdefault(key, {"chat": None, "messages": []})
        conversation = st.container()
        question = st.chat_input("Ask about this log")
        with conversation:
            for role, text in state["messages"]:
                st.chat_message(role).markdown(safe_markdown(text))
            if question:
                st.chat_message("user").markdown(safe_markdown(question))
                answer = self._answer(question, result, state)
                st.chat_message("assistant").markdown(safe_markdown(answer))
                # Saved together, so a run cut short by a new question leaves no question without an answer.
                state["messages"].extend([("user", question), ("assistant", answer)])

    def _answer(self, question: str, result: TriageResult, state: dict) -> str:
        try:
            if state["chat"] is None:
                state["chat"] = LogChat(self._choice.create(), LogTools(result, self._redactor, self._reputation))
            with st.spinner("Searching the log..."):
                return state["chat"].ask(question)
        except LlmError as error:
            return f"The analyst is unavailable: {error}"


    def _guard(self, result: TriageResult) -> None:
        st.caption("Guard mode proposes containment for serious incidents. Nothing is applied here: tick the "
                   "actions you approve, download the rules, review them and apply them yourself.")
        left, right = st.columns(2)
        levels = [Severity.CRITICAL.name, Severity.HIGH.name, Severity.MEDIUM.name, Severity.LOW.name]
        level = left.selectbox("Act on incidents of at least", levels, index=1)
        format_name = right.selectbox("Rule format", FORMATS)
        plan = BlockPlanner(self._reputation, Severity[level]).plan(result.incidents)
        for note in plan.notes:
            st.info(escape_markdown(note))
        if not plan.actions:
            st.success("Nothing to block at this level.")
            return

        approved = []
        for action in plan.actions:
            verb = "Block IP" if action.kind == BLOCK_IP else "Lock account"
            label = f"{verb} {action.target} · {action.incident_id} [{action.severity}]"
            if st.checkbox(escape_markdown(label), key=f"guard:{action.key}"):
                approved.append(action)
        if not approved:
            st.caption("No action approved yet.")
            return
        rules = RuleExporter().export(approved, format_name)
        st.code(rules, language="nginx" if format_name == "nginx" else "bash")
        st.download_button("Download approved rules", rules,
                           file_name="blocklist.conf" if format_name == "nginx" else "blocklist.sh")


def main() -> None:
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    Dashboard(Settings.from_environment()).render()
