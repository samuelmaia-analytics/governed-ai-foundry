"""Transport-independent MCP tool contract for the synthetic governance pilot."""

from src.synthetic_catalog import PILOT_QUESTIONS, retrieve_synthetic_hits

TOOL_NAME = "read_synthetic_governance_evidence"
READ_SCOPE = "governance.synthetic.read"


def tool_definition() -> dict:
    return {
        "name": TOOL_NAME,
        "description": "Read evidence from the synthetic governance pilot knowledge base.",
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "inputSchema": {
            "type": "object",
            "properties": {"question": {"type": "string", "enum": list(PILOT_QUESTIONS)}},
            "required": ["question"],
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "evidence": {
                    "type": "array",
                    "maxItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {"id": {"type": "string"}, "quote": {"type": "string"}},
                        "required": ["id", "quote"],
                        "additionalProperties": False,
                    },
                },
            },
            "required": ["evidence"],
            "additionalProperties": False,
        },
    }


def read_evidence(arguments: object, *, scopes: frozenset[str] = frozenset()) -> dict:
    # The server adapter must pass scopes from a verified identity, never tool arguments.
    if READ_SCOPE not in scopes:
        raise PermissionError("Synthetic governance evidence scope required")
    if (
        not isinstance(arguments, dict)
        or arguments.keys() != {"question"}
        or not isinstance(arguments["question"], str)
        or arguments["question"] not in PILOT_QUESTIONS
    ):
        raise ValueError("Invalid synthetic governance question")
    hits = retrieve_synthetic_hits(arguments["question"])
    return {"evidence": [{"id": hit.citation, "quote": hit.chunk.text} for hit in hits]}
