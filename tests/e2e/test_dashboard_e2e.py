import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e
TIMEOUT = 60_000
expect.set_options(timeout=TIMEOUT)


@pytest.fixture
def logs_page(page: Page, dashboard_url: str) -> Page:
    page.set_default_timeout(TIMEOUT)
    page.goto(dashboard_url)
    page.get_by_role("button", name="Check your logs").click()
    expect(page.get_by_role("heading", name="Check your logs")).to_be_visible()
    return page


@pytest.fixture
def dashboard(logs_page: Page) -> Page:
    choose(logs_page, "Or try a sample log", "attack_scenario")
    expect(logs_page.get_by_text("Incidents, most severe first")).to_be_visible()
    return logs_page


def choose(page: Page, label: str, text: str) -> None:
    expect(page.locator("[data-test-script-state=notRunning]")).to_be_visible()
    picker = page.get_by_role("combobox", name=label)
    picker.click()
    picker.fill(text)
    page.get_by_role("option").filter(has_text=text).click()


def metric(page: Page, label: str):
    return page.get_by_test_id("stMetric").filter(has_text=label).get_by_test_id("stMetricValue")


def test_sample_log_shows_counts_and_most_severe_incident(dashboard: Page):
    expect(metric(dashboard, "Alerts")).to_have_text("9")
    expect(metric(dashboard, "Incidents")).to_have_text("2")
    expect(metric(dashboard, "Critical")).to_have_text("1")
    expect(dashboard.get_by_role("heading", name="INC-002 · 198.51.100.23")).to_be_visible()
    expect(dashboard.get_by_text("is on the blocklist(s)")).to_be_visible()


def test_opening_another_incident(dashboard: Page):
    choose(dashboard, "Open an incident", "INC-001")

    expect(dashboard.get_by_role("heading", name="INC-001 · 203.0.113.7")).to_be_visible()


def test_uploaded_log_is_triaged_and_shown_literally(logs_page: Page, tmp_path):
    log = tmp_path / "upload.log"
    log.write_text(
        '203.0.113.66 - - [22/Dec/2026:10:00:00 +0500] "GET /?q=[click](http://evil.test)%27%20OR%20%271%27=%271 '
        'HTTP/1.1" 200 1 "-" "sqlmap/1.8"\n', encoding="utf-8")

    logs_page.locator("input[type=file]").set_input_files(str(log))

    expect(metric(logs_page, "Log events")).to_have_text("1")
    expect(logs_page.get_by_role("heading", name="INC-001 · 203.0.113.66")).to_be_visible()
    assert logs_page.locator("a[href*='evil.test']").count() == 0


def test_chat_explains_how_to_turn_on_ai(dashboard: Page):
    dashboard.get_by_role("tab", name="Ask the log").click()

    expect(dashboard.get_by_text("Chat needs the AI analyst")).to_be_visible()


def test_guard_mode_shows_rules_only_after_approval(dashboard: Page):
    dashboard.get_by_role("tab", name="Guard mode").click()
    expect(dashboard.get_by_text("No action approved yet.")).to_be_visible()

    dashboard.get_by_text("Block IP 198.51.100.23").click()

    expect(dashboard.get_by_text("iptables -I INPUT -s 198.51.100.23 -j DROP")).to_be_visible()
    with dashboard.expect_download() as download:
        dashboard.get_by_role("button", name="Download approved rules").click()
    assert download.value.suggested_filename == "blocklist.sh"


def test_header_and_footer_lead_to_contact_page(logs_page: Page):
    header = logs_page.get_by_test_id("stHeader")
    for name in ("Home", "Check your logs", "Contact us"):
        expect(header.get_by_role("link", name=name)).to_be_visible()
    expect(logs_page.get_by_role("link", name="Source code on GitHub")).to_be_visible()

    header.get_by_role("link", name="Contact us").click()
    logs_page.get_by_label("Your name").fill("Ali")
    logs_page.get_by_label("Subject").fill("A question")
    logs_page.get_by_label("Message").fill("Does it read IIS logs?")
    logs_page.get_by_role("button", name="Prepare message").click()

    expect(logs_page.get_by_text("Your message is ready")).to_be_visible()
