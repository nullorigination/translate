# Security

Use the skill alone if your client supports it. It requires no installed Python packages.

For MCP, use the current hash-locked requirements in a dedicated virtual environment and restart the client. Do not expose this local stdio process through a network proxy. The server has no network authentication layer.

## Trust boundary

- Only run trusted copies. The local process inherits your account's permissions. Python isolated mode does not sandbox it.
- The skill file is trusted configuration. Inputs are JSON-encoded for the host model. This preserves field boundaries but cannot guarantee that a model will ignore instructions embedded in user text.
- Remove secrets before entering text. Your client or provider may already have received it before MCP runs. The server rejects some recognizable tokens, private key headers and password assignments. Pattern matching can miss secrets or block examples. The standalone skill runs entirely in the host without these checks.
- The server keeps no prompt history. It suppresses SDK logging and returns generic field validation errors. Client logs, protocol diagnostics and provider retention are outside its control.
- Each newline-delimited message is limited to 256 KiB before JSON parsing. Oversized frames, invalid UTF-8 or broken JSON close the local session. Restart the client if needed. This limit provides no rate control.
- Use a separate chat without tools or sensitive context for untrusted text. Check the result for invented permissions and instructions before reusing it.
- Keep evaluation data private. Import untrusted answers as plain text in spreadsheet tools and avoid evaluating formulas.

## Maintaining the lock

Review SDK advisories and dependency changes before upgrading. Update requirements.in and regenerate from the project root.

```sh
uv pip compile --universal --python-version 3.11 --generate-hashes --no-header --upgrade requirements.in -o requirements.txt
uvx --from pip-audit pip-audit --disable-pip -r requirements.txt
```

Run the tests in clean environments. A dependency scan covers known advisories for the selected environment. It cannot certify a deployment.

## Reporting

Send a minimal, redacted report to the maintainer via the profile linked in the README. Include the affected revision and client. Keep credentials, user prompts and private logs out of public issues.
