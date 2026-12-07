"""Show the DMTools node schema as an HTML table, e.g. in a notebook."""
import html
import json

HEADERS = [
    "Field", "Required", "Type", "Default",
    "Default node value", "Allowed values", "Description",
]

_TH_STYLE = ("text-align:left; vertical-align:top; "
             "border:1px solid #ccc; padding:6px;")
_TD_STYLE = "vertical-align:top; border:1px solid #ccc; padding:6px;"


def _cell_text(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)
    return html.escape(str(value)).replace("\n", "<br>")


def schema_table_html(schema_response):
    """
    Build an HTML table describing each field of a node schema.

    schema_response: the dict returned by APIClient.schema().
    Returns the table as an HTML string.
    """
    if not isinstance(schema_response, dict) or "schema" not in schema_response:
        raise ValueError(f"Not a schema response: {schema_response!r}")

    schema = schema_response["schema"]
    default_properties = (schema_response.get("default_node") or {}).get("properties", {})
    required = set(schema.get("required", []))

    parts = ["<table style='border-collapse:collapse;'>", "<thead><tr>"]
    for header in HEADERS:
        parts.append(f"<th style='{_TH_STYLE}'>{html.escape(header)}</th>")
    parts.append("</tr></thead><tbody>")

    for name, details in schema.get("properties", {}).items():
        row = [
            name,
            "Yes" if name in required else "No",
            details.get("type", ""),
            details.get("default"),
            default_properties.get(name),
            details.get("enum", ""),
            details.get("description", ""),
        ]
        parts.append("<tr>")
        for value in row:
            parts.append(f"<td style='{_TD_STYLE}'>{_cell_text(value)}</td>")
        parts.append("</tr>")

    parts.append("</tbody></table>")
    return "".join(parts)


def display_schema(client, node_type="Data"):
    """
    Fetch the schema for node_type with an APIClient and display it as a
    table in a Jupyter/Colab notebook. Returns the HTML string.
    """
    # Imported here so the rest of the library works without IPython.
    from IPython.display import HTML, display

    table = schema_table_html(client.schema(node_type=node_type))
    display(HTML(table))
    return table
