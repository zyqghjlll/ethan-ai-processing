"""Expose the record service to local MCP clients over stdio."""

from mcp.server.fastmcp import FastMCP

from record_service import save_record as save_to_service

mcp = FastMCP("ethan-records")


@mcp.tool()
def save_record(
    source_name: str,
    user_token: str,
    timestamp: str,
    content_json: str,
) -> dict[str, int]:
    """Save a JSON record and return its committed ID. Reuse the timestamp on retries.

    Pass a timezone-aware ISO 8601 timestamp and a JSON object encoded as a string.
    For English practice, include original_text, revised_text, improvement_notes,
    and the full Response section as response_text.
    """
    return {
        "record_id": save_to_service(
            source_name=source_name,
            user_token=user_token,
            timestamp=timestamp,
            content_json=content_json,
        )
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
