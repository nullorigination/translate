<div align="center">

# $translate

**Say it how it comes out. Get a prompt you can use.**

[Quick start](#quick-start) · [Examples](#examples) · [Local MCP](#local-mcp) · [Privacy](#privacy) · [Tests](TEST.md)

[Jayden Leger](https://www.linkedin.com/in/jayden-leger/) · Founder & CEO

</div>

---

> **You**  
> $translate we redid the homepage and signups went up. help me prove it worked

> **Example prompt**  
> Estimate how much of the signup increase we can attribute to the redesign. Compare conversion rates before and after launch by traffic source. Check whether a campaign or a shift in visitor mix could explain the change. Tell me what the data leaves unresolved.

## Quick start

[Download the source](https://github.com/nullorigination/translate/archive/refs/heads/main.zip) and extract it. For Codex on macOS or Linux, open a terminal in the extracted folder and run

```sh
mkdir -p "$HOME/.agents/skills"
cp -Ri skills/translate "$HOME/.agents/skills/"
```

Start a fresh session and type `$translate` followed by your idea. If asked about an existing installation, review any local changes before replacing files.

For other skill clients, install [skills/translate](skills/translate). The skill is plain text. Your existing model does the rewrite. You only need Python if you choose MCP.

## Examples

| You type after `$translate` | What to expect |
| --- | --- |
| Make checkout faster. Leave payments alone. | A prompt to trace the delay and verify the payment flow stays intact. |
| Fit this entire 90-word quote in 50 words, verbatim. | One question asking which requirement takes priority. |
| Make the last line hurt more without singing louder. | A vocal exercise prompt that varies timing at a fixed volume. |

V2 keeps a complete prompt as written. When a request depends on a shaky assumption, it asks the model to test it. [Read the rules](skills/translate/SKILL.md).

## Local MCP

Use this route if your client supports local stdio servers. Pick either the skill or MCP. Both read the same instructions.

<details>
<summary>Install or upgrade on macOS and Linux</summary>

Use Python 3.11 or 3.12. From the project root, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
.venv/bin/python -I -B test_server.py
```

With Codex CLI, register the server once from its permanent location.

```sh
codex mcp add translate -- "$PWD/.venv/bin/python" -I -B "$PWD/server.py"
codex mcp get translate
```

Restart the MCP client after upgrading. An older checkout may still use MCP SDK 1.29.0. This release pins 1.30.0.

</details>

<details>
<summary>Configure another MCP client</summary>

Merge this entry into the client's configuration. Replace both paths. On Windows the virtual environment uses `Scripts/python.exe`.

```json
{
  "mcpServers": {
    "translate": {
      "command": "/absolute/path/to/translate/.venv/bin/python",
      "args": ["-I", "-B", "/absolute/path/to/translate/server.py"]
    }
  }
}
```

</details>

Choose `translate` in the prompt picker. Supply `idea`, optionally adding `focus` and `constraints`. For tool-only clients, ask the model to use `prepare_translation` and return the rewritten prompt. A raw MCP inspector shows the instructions your model receives.

## Privacy

The local server reads the bundled skill and returns the supplied text to your client. It opens no listening port and makes no model calls. Your client may log requests or send them to a provider. Remove secrets before pasting. The MCP server rejects some recognizable credentials. The standalone skill has no local filter. Use a chat with tools disabled and review the rewrite before running it.

[Security and updates](SECURITY.md) · [Testing guide](TEST.md)
