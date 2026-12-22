import inspect
import json
import typing
from collections.abc import Callable
from dataclasses import dataclass

from pydantic import BaseModel, ValidationError, create_model


@dataclass(frozen=True)
class ToolSpec:
    """A Python function described as a JSON-schema tool, for providers that do not call functions themselves."""

    name: str
    description: str
    parameters: dict
    arguments: type[BaseModel]
    function: Callable

    @classmethod
    def from_function(cls, function: Callable) -> "ToolSpec":
        hints = typing.get_type_hints(function)
        fields = {}
        for name, parameter in inspect.signature(function).parameters.items():
            default = ... if parameter.default is inspect.Parameter.empty else parameter.default
            fields[name] = (hints.get(name, str), default)
        arguments = create_model(f"{function.__name__}_arguments", **fields)
        schema = arguments.model_json_schema()
        schema.pop("title", None)
        for field in schema.get("properties", {}).values():
            field.pop("title", None)
        return cls(function.__name__, inspect.getdoc(function) or function.__name__, schema, arguments, function)


class ToolBox:
    """Runs the tool calls a model asks for. Bad arguments and tool errors go back to the model as text."""

    def __init__(self, functions: list[Callable]) -> None:
        self.specs = [ToolSpec.from_function(function) for function in functions]
        self._by_name = {spec.name: spec for spec in self.specs}

    def run(self, name: str, raw_arguments: str | dict) -> tuple[str, bool]:
        spec = self._by_name.get(name)
        if spec is None:
            return json.dumps({"error": f"Unknown tool {name}."}), True
        try:
            values = json.loads(raw_arguments or "{}") if isinstance(raw_arguments, str) else raw_arguments
            checked = spec.arguments.model_validate(values)
            result = spec.function(**checked.model_dump())
        except (json.JSONDecodeError, ValidationError, ValueError, TypeError) as error:
            return json.dumps({"error": str(error)}), True
        return json.dumps(result, default=str), False
