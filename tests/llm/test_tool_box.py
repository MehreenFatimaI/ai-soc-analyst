import json

from socanalyst.llm.tool_box import ToolBox


class Tools:
    def search(self, ip: str = "", limit: int = 10) -> dict:
        """Find events from one IP."""
        return {"ip": ip, "limit": limit}

    def explode(self) -> str:
        """Always fails."""
        raise ValueError("no log is open")


def test_schema_comes_from_the_signature_and_docstring():
    spec = ToolBox([Tools().search]).specs[0]

    assert (spec.name, spec.description) == ("search", "Find events from one IP.")
    assert spec.parameters["properties"] == {"ip": {"default": "", "type": "string"},
                                             "limit": {"default": 10, "type": "integer"}}


def test_runs_a_call_from_json_text():
    result, failed = ToolBox([Tools().search]).run("search", '{"ip": "203.0.113.7", "limit": "3"}')

    assert (json.loads(result), failed) == ({"ip": "203.0.113.7", "limit": 3}, False)


def test_bad_calls_return_errors_to_the_model():
    box = ToolBox([Tools().search, Tools().explode])

    assert box.run("search", '{"limit": "many"}')[1] is True
    assert box.run("search", "{not json")[1] is True
    assert box.run("delete_logs", {})[1] is True
    assert box.run("explode", {}) == (json.dumps({"error": "no log is open"}), True)
