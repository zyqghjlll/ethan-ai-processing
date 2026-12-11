"""Save English-learning records through the local stdio MCP server."""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def save(entry):
    content = {name: entry[name] for name in (
        'original_text', 'revised_text', 'improvement_notes', 'response_text'
    )}
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).resolve().with_name('record_mcp.py'))],
        env={name: os.environ[name] for name in ('ENGLISH_PRACTICE_DB_PATH',)
             if name in os.environ},
    )
    async with stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            result = await session.call_tool('save_record', {
                'source_name': 'english-first-dialogue',
                'user_token': 'mock-ethan',
                'timestamp': entry['timestamp'],
                'content_json': json.dumps(content, ensure_ascii=False),
            })
    # Raise after closing the transport so task groups do not wrap service errors.
    if result.isError:
        details = '\n'.join(block.text for block in result.content
                            if block.type == 'text')
        raise RuntimeError('Record save failed: ' + (details or 'MCP service returned an error without details'))
    if not result.structuredContent or 'record_id' not in result.structuredContent:
        raise RuntimeError('Record save failed: MCP response is missing record_id')
    return result.structuredContent['record_id']


def main():
    try:
        record_id = asyncio.run(save(json.load(sys.stdin)))
    except (RuntimeError, ValueError, KeyError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print(json.dumps({'record_id': record_id}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
