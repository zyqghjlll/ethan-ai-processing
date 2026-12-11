# ethan-ai-processing

## Local record storage through MCP

Install `requirements-mcp.txt` in the project's virtual environment. Register
`record_mcp.py` as a local stdio server in Codex, using absolute paths to the
virtual environment's Python interpreter and the script:

```sh
codex mcp add ethan-records -- /absolute/path/to/.venv/bin/python /absolute/path/to/record_mcp.py
```

In a new Codex chat, ask it to call `ethan-records`'s `save_record` tool with a
sample entry. It accepts `source_name`, `user_token` (a mock user identifier),
`timestamp` (ISO 8601 with a time zone), and `content_json` (a JSON object
encoded as a string). You can use this body:

```json
{
  "original_text": "I has an idea.",
  "revised_text": "I have an idea.",
  "improvement_notes": "Use have with I.",
  "response_text": "Tell me about your idea."
}
```

The tool returns `record_id` after committing the write. Calling it again with
the same arguments returns the same ID. The service stores the reply separately
under that ID. Set `ENGLISH_PRACTICE_DB_PATH` in the server environment to choose
the SQLite file. The default is `~/.ethan-ai-processing/english-practice.sqlite3`.

## Standalone LiteLLM + Groq example

This example sends a sample message to Groq through LiteLLM and prints the
response. It runs independently of the existing FastAPI `/classify` endpoint.
Integrating the two is reserved for a later issue.

From the project directory, create and activate a virtual environment (or activate
your existing one), then install the example's dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-example.txt
```

If you do not already have a `.env` file, copy `.env.example` to `.env`. If you
already have one, add any missing settings without overwriting your existing key.
Set `GROQ_API_KEY` to your key from the [Groq console](https://console.groq.com/keys).
Optionally set `GROQ_MODEL` to a Groq model ID; the default is
`openai/gpt-oss-20b`. Do not include the `groq/` prefix: the script adds it.
You can also export these variables in your shell; shell values take precedence.

```sh
python litellm_example.py
```

A successful run prints a short response. This makes a real API request and
requires network access, a valid API key, and access to the selected model.
If the provider rejects the request, check the reported error, your key, model
access, and account limits. Requests use a 30-second timeout.

Keep credentials in `.env` (already ignored by Git) or your shell environment.
Never put real keys in `.env.example` or commit them.

See the [LiteLLM Groq documentation](https://docs.litellm.ai/docs/providers/groq)
for provider configuration. `requirements-example.txt` installs only dependencies
for this standalone example; it does not install the existing FastAPI application.

### Saving from a restricted workspace

The English First Dialogue helper delegates to `record_client.py`. The client
preserves MCP service error details and returns a nonzero exit status on failure.
Run it with the project's Python interpreter and pass the entry JSON on stdin.

If saving reports `attempt to write a readonly database`, grant the execution
session write access to the database **directory**, including SQLite journal
files. Being able to read the database or begin a transaction does not prove an
insert can succeed. Alternatively, explicitly set `ENGLISH_PRACTICE_DB_PATH` to
a writable location; this selects a separate database and does not migrate old
records. The client never silently falls back to a different database.

Retry with the original timestamp and payload after resolving access. Identical
retries return the existing ID; different content with the same identity is
rejected. Use the actual message timestamp rather than an invented fixed time.

Run regression tests with `python -m unittest discover -s tests -v`.
