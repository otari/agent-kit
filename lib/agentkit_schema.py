"""A small JSON Schema checker for the schemas agent-kit ships (workflow/*.schema.json). Standard library only.

Supports the subset the kit uses: type, enum, const, required, properties, additionalProperties, items, minimum,
minLength, allOf and if/then/else. Unknown keywords are ignored. validate() returns a list of "<path>: <problem>" messages;
an empty list means the instance is valid."""
from __future__ import annotations

_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def _equal(a, b) -> bool:
    # JSON equality: True is not 1
    return type(a) is type(b) and a == b if isinstance(a, bool) or isinstance(b, bool) else a == b


def validate(instance, schema: dict, path: str = "$") -> list[str]:
    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors

    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_TYPES.get(name, lambda v: True)(instance) for name in types):
            return [f"{path}: expected {' or '.join(types)}, got {type(instance).__name__}"]

    if "enum" in schema and not any(_equal(instance, e) for e in schema["enum"]):
        errors.append(f"{path}: {instance!r} is not one of {schema['enum']}")
    if "const" in schema and not _equal(instance, schema["const"]):
        errors.append(f"{path}: must be {schema['const']!r}")
    if "minimum" in schema and _TYPES["number"](instance) and instance < schema["minimum"]:
        errors.append(f"{path}: {instance} is less than {schema['minimum']}")
    if "minLength" in schema and isinstance(instance, str) and len(instance) < schema["minLength"]:
        errors.append(f"{path}: must not be empty" if schema["minLength"] == 1 else
                      f"{path}: shorter than {schema['minLength']}")

    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required '{key}'")
        props = schema.get("properties", {})
        for key, value in instance.items():
            if key in props:
                errors += validate(value, props[key], f"{path}.{key}")
            else:
                extra = schema.get("additionalProperties", True)
                if extra is False:
                    errors.append(f"{path}: unexpected property '{key}'")
                elif isinstance(extra, dict):
                    errors += validate(value, extra, f"{path}.{key}")

    if isinstance(instance, list) and isinstance(schema.get("items"), dict):
        for i, item in enumerate(instance):
            errors += validate(item, schema["items"], f"{path}[{i}]")

    for sub in schema.get("allOf", []):
        errors += validate(instance, sub, path)

    if "if" in schema:
        branch = "then" if not validate(instance, schema["if"], path) else "else"
        if branch in schema:
            errors += validate(instance, schema[branch], path)

    return errors
