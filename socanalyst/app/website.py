import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from socanalyst.app.contact import ContactPage
from socanalyst.app.dashboard import Dashboard
from socanalyst.app.home import HomePage
from socanalyst.config import PROJECT_ROOT, Settings

ASSETS = Path(__file__).parent / "assets"


class Website:
    """The shared frame of the site: header with navigation, the chosen page, and the footer."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._logs = st.Page(Dashboard(settings).render, title="Check your logs", url_path="check-your-logs")
        self._home = st.Page(HomePage(self._logs).render, title="Home", url_path="home", default=True)
        self._contact = st.Page(ContactPage(settings).render, title="Contact us", url_path="contact-us")

    def render(self) -> None:
        st.set_page_config(page_title="AI SOC Analyst", page_icon=":material/shield:", layout="wide")
        st.html(ASSETS / "style.css")
        st.logo(ASSETS / "logo.svg", size="large")
        page = st.navigation([self._home, self._logs, self._contact], position="top")
        page.run()
        self._footer()

    def _footer(self) -> None:
        with st.container(key="footer"):
            about, pages, more = st.columns([2, 1, 1], gap="large")
            about.markdown("**AI SOC Analyst**\n\nFinds attacks in server logs and explains them in plain language. "
                           "A person approves every action.")
            with pages:
                st.markdown("**Pages**")
                for page in (self._home, self._logs, self._contact):
                    st.page_link(page)
            more.markdown(f"**Project**\n\n[Source code on GitHub]({self._settings.repository_url})\n\n"
                          "Built with Streamlit, ChromaDB and MCP")


def main() -> None:
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    Website(Settings.from_environment()).render()
