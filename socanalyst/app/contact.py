from urllib.parse import quote

import streamlit as st

from socanalyst.config import Settings


class ContactPage:
    """Prepares a message; the visitor sends it from their own email app or GitHub account."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def render(self) -> None:
        st.title("Contact us", anchor=False)
        st.markdown("Found a bug, or have a question or an idea? Write it here.")
        form_column, info_column = st.columns([3, 2], gap="large")
        with form_column, st.form("contact"):
            name = st.text_input("Your name", max_chars=80)
            subject = st.text_input("Subject", max_chars=120)
            message = st.text_area("Message", height=180, max_chars=2000)
            submitted = st.form_submit_button("Prepare message", type="primary")
        with form_column:
            if submitted:
                self._show_link(name.strip(), subject.strip(), message.strip())
        with info_column:
            st.subheader("Before you send", anchor=False)
            st.markdown("- Do not include passwords, keys or real log lines.\n"
                        "- For a bug, say what you did, what you expected and what happened.")
            if not self._settings.contact_email:
                st.markdown("- Messages are sent as GitHub issues, so you need a GitHub account.")
            st.link_button("Project on GitHub", self._settings.repository_url, icon=":material/code:")

    def _show_link(self, name: str, subject: str, message: str) -> None:
        if not (name and subject and message):
            st.error("Fill in your name, a subject and a message.")
            return
        where = "your email app" if self._settings.contact_email else "GitHub"
        st.success(f"Your message is ready. Open {where} to send it.")
        st.link_button(f"Open {where}", self.message_url(name, subject, message), type="primary")

    def message_url(self, name: str, subject: str, message: str) -> str:
        body = quote(f"{message}\n\nFrom: {name}")
        if self._settings.contact_email:
            return f"mailto:{self._settings.contact_email}?subject={quote(subject)}&body={body}"
        return f"{self._settings.repository_url}/issues/new?title={quote(subject)}&body={body}"
