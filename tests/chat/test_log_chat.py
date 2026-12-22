from socanalyst.chat import LogChat, LogTools
from socanalyst.chat.log_chat import SYSTEM_PROMPT
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor


class FakeSession:
    def __init__(self, answer: str) -> None:
        self.answer = answer
        self.sent: list[str] = []

    def send(self, message: str) -> str:
        self.sent.append(message)
        return self.answer


class FakeModel:
    def __init__(self, answer: str = "8 failed logins (lines 26-33).") -> None:
        self.session = FakeSession(answer)
        self.system = ""
        self.tools: list = []

    def start_chat(self, system, tools):
        self.system, self.tools = system, tools
        return self.session


def make_chat(model: FakeModel) -> LogChat:
    return LogChat(model, LogTools(TriagePipeline().run_lines([]), Redactor()))


def test_starts_chat_with_rules_and_read_only_tools():
    model = FakeModel()

    make_chat(model)

    assert model.system == SYSTEM_PROMPT
    assert [tool.__name__ for tool in model.tools] == [
        "overview", "list_incidents", "get_incident", "search_events", "top_values", "get_lines", "check_ip",
    ]


def test_sends_the_trimmed_question():
    model = FakeModel()

    answer = make_chat(model).ask("  Who failed to log in?  ")

    assert answer == "8 failed logins (lines 26-33)."
    assert model.session.sent == ["Who failed to log in?"]


def test_empty_and_long_questions_are_not_sent():
    model = FakeModel()
    chat = make_chat(model)

    assert "Please type" in chat.ask("   ")
    assert "under 1000 characters" in chat.ask("x" * 1001)
    assert model.session.sent == []


def test_empty_answer_gets_a_clear_message():
    assert "could not find" in make_chat(FakeModel(answer="  ")).ask("Anything?")
