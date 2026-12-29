from streamlit.testing.v1 import AppTest

from socanalyst.app.contact import ContactPage
from socanalyst.config import Settings


def website():
    from socanalyst.app.website import Website
    from socanalyst.config import Settings

    Website(Settings.from_environment()).render()


def contact_page():
    from socanalyst.app.contact import ContactPage
    from socanalyst.config import Settings

    ContactPage(Settings.from_environment()).render()


def settings(contact_email: str = "") -> Settings:
    return Settings(None, "", "", "", "https://github.com/example/project", contact_email)


def test_home_page_explains_the_project():
    app = AppTest.from_function(website, default_timeout=120).run()

    assert not app.exception
    assert app.title[0].value == "Find the attack hidden in your server logs"
    assert [header.value for header in app.header] == [
        "Why it exists", "How it works", "The RAG network behind each explanation", "What it cannot do yet"]


def test_contact_form_needs_every_field():
    app = AppTest.from_function(contact_page, default_timeout=120).run()

    app.button[0].click().run()

    assert "Fill in" in app.error[0].value


def test_message_opens_a_github_issue_by_default():
    url = ContactPage(settings()).message_url("Ali", "A & B?", "Hello")

    assert url == "https://github.com/example/project/issues/new?title=A%20%26%20B%3F&body=Hello%0A%0AFrom%3A%20Ali"


def test_message_opens_email_when_an_address_is_set():
    url = ContactPage(settings("team@example.org")).message_url("Ali", "Hi", "Hello")

    assert url.startswith("mailto:team@example.org?subject=Hi&body=Hello")
