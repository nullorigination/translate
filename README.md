<div align="center">

<h1><a href="https://github.com/nullorigination/translate">$translate</a></h1>

### Turn rough thoughts into prompts you can reuse.

Describe the idea in your own words. Your AI fills in the questions an expert would ask.

<p>
  <a href="#install-the-skill"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent-Skill-2364CF?style=flat-square"></a>
  <a href="#connect-through-local-mcp"><img alt="MCP local stdio" src="https://img.shields.io/badge/MCP-local%20stdio-087F70?style=flat-square"></a>
  <a href="requirements.txt"><img alt="Python 3.11 or 3.12 for MCP" src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-7954BF?style=flat-square"></a>
</p>

**[See an example](#example)** &nbsp; · &nbsp; **[Install the skill](#install-the-skill)** &nbsp; · &nbsp; **[Connect MCP](#connect-through-local-mcp)** &nbsp; · &nbsp; **[Run the tests](#verification-and-privacy)**

**[Jayden Leger](https://www.linkedin.com/in/jayden-leger-a4457a277/)** &nbsp; · &nbsp; Founder &amp; CEO

</div>

---

## Example

**V2** checks whether your request makes sense before rewriting it. Clear prompts can pass through unchanged. Missing details only trigger a question when they would change the work.

> $translate Signups rose after we changed the homepage. Prove the redesign caused it.

**Example rewrite**

> Assess whether the homepage change explains the increase in signups. Compare similar periods, account for changes in traffic sources and state what evidence would change the conclusion.

[Compare raw requests, V1 and V2 on 100 cases](TEST.md#v2-comparison) · [Read the decision rules](skills/translate/SKILL.md)

### Engineering example

**What you type**

> $translate dev — checkout freezes on mobile. Find out why. Don't touch payments.

**What you get**

> Investigate the mobile checkout freeze without changing payment code. Identify the smallest reproducible case, separate observations from likely causes and suggest a regression check. Report any gaps in what you could verify.

Use the skill if your client supports it, or connect the local MCP server. Both use your existing model to write the prompt. Neither requires a separate API key.

## Install the skill

After downloading and extracting this repository, run these commands from the folder containing this README on macOS or Linux. The copy stops if a skill named translate already exists.

~~~sh
mkdir -p "$HOME/.agents/skills"
test ! -e "$HOME/.agents/skills/translate" && cp -R skills/translate "$HOME/.agents/skills/"
~~~

In Codex, use the skill selector or type `$translate` followed by your request. If you use another skill-aware client, use its skill directory and invocation syntax. For a GitHub skill installer, select the repository subdirectory [skills/translate](skills/translate/SKILL.md).

- `$translate vocals — make my last line hit harder without singing louder`
- `$translate closer + email — buyer wants proof. Keep it under 70 words. No invented numbers.`
- `$translate help me choose a location for my short film`

## Connect through local MCP

Use Python 3.11 or 3.12. Keep the extracted folder in a permanent location. From this directory on macOS or Linux run

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python test_server.py
~~~

For Codex CLI, register the server and check its configuration.

~~~sh
codex mcp add translate -- "$PWD/.venv/bin/python" -I -B "$PWD/server.py"
codex mcp get translate
~~~

For clients that use mcpServers JSON, merge this entry into the existing configuration and replace both paths. On Windows use the virtual environment's Scripts/python.exe.

~~~json
{
  "mcpServers": {
    "translate": {
      "command": "/absolute/path/to/translate/.venv/bin/python",
      "args": ["-I", "-B", "/absolute/path/to/translate/server.py"]
    }
  }
}
~~~

Select the **translate** prompt in clients with a prompt picker. Supply **idea** and, optionally, **focus** and **constraints**. If your client only exposes tools, ask it to “Use prepare_translation to rewrite my idea into a prompt. Return the finished prompt only. My idea is …”

The server returns a structured brief for the host model to apply. A raw MCP inspector shows that brief. It does not generate a completion itself. A GitHub URL is a source location, not a hosted MCP endpoint. This package uses local stdio and does not support remote-only connectors.

## Verification and privacy

For the simplest setup use the skill alone. It contains instructions only. Keep MCP local and only install code you trust. Run in a dedicated environment without secrets. Review each output before using it in a client that can take actions. The server limits idea, focus and constraints to 16,000, 256 and 4,000 characters respectively after parsing.

[Protocol test](test_server.py) checks discovery, requests, input handling and consistency between both interfaces. [Quality check](TEST.md) compares model outputs on actual tasks. Model behavior varies. Review prompts before running them.

The server reads the bundled skill and passes requests through stdio. It has no application database or external model calls. Your AI client may transmit inputs to its provider. Use redacted examples.
