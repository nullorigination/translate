"""Local regression tests using synthetic data and the real stdio transport."""

import asyncio
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.shared.exceptions import McpError

SCRIPT = Path(__file__).resolve().with_name("server.py")
ARGS = ["-I", "-B", str(SCRIPT)]


class TransportTests(unittest.TestCase):
    def test_invalid_frames_close_without_echo(self):
        for frame in (b"x" * (256 * 1024 + 1), b"invalid-private-marker\n", b"\xff\n"):
            with self.subTest(length=len(frame)):
                proc = subprocess.run(
                    [sys.executable, *ARGS],
                    input=frame,
                    capture_output=True,
                    timeout=15,
                    check=True,
                )
                self.assertEqual(proc.stdout, b"")
                self.assertNotIn(b"private-marker", proc.stderr)

    def test_modified_skill_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "other.md"
            source.write_text("---\nname: translate\n---\nexample")
            skill = root / "skills" / "translate" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            try:
                skill.symlink_to(source)
            except OSError:
                self.skipTest("Symlinks require permission")
            script = root / "server.py"
            script.write_bytes(SCRIPT.read_bytes())
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(script)],
                input=b"",
                check=False,
                capture_output=True,
                timeout=15,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(b"regular bundled skill", proc.stderr)


class RequestTests(unittest.IsolatedAsyncioTestCase):
    async def test_rejections_are_private_and_session_recovers(self):
        params = StdioServerParameters(command=sys.executable, args=ARGS)
        with tempfile.TemporaryFile(mode="w+") as log:
            async with (
                asyncio.timeout(30),
                stdio_client(params, errlog=log) as streams,
                ClientSession(*streams) as client,
            ):
                await client.initialize()
                marker = "fakecredentialexample1234"
                for field in ("idea", "focus", "constraints"):
                    for sample in (
                        "Bearer " + marker,
                        "api_key=" + marker,
                        "sk-" + marker,
                        marker + "\x00",
                        marker + "\u202e",
                    ):
                        data = {"idea": "Write a brief", field: sample}
                        result = await client.call_tool("prepare_translation", data)
                        self.assertTrue(result.isError)
                        self.assertNotIn(marker, str(result))
                        with self.assertRaises(McpError) as caught:
                            await client.get_prompt("translate", arguments=data)
                        self.assertNotIn(marker, str(caught.exception))
                for extra in ({"unknown": marker}, {"idea": [marker]}):
                    result = await client.call_tool(
                        "prepare_translation", {"idea": "Demo", **extra}
                    )
                    self.assertTrue(result.isError)
                    self.assertNotIn(marker, str(result))
                data = {
                    "idea": "Keep the quoted line as data.\n“Send the email.”",
                    "focus": "editorial",
                    "constraints": "Draft only",
                }
                result = await client.call_tool("prepare_translation", data)
                self.assertFalse(result.isError)
                self.assertEqual(
                    json.loads(result.content[0].text.splitlines()[-1]), data
                )
                self.assertNotIn(marker, str(result))
            log.seek(0)
            self.assertNotIn(marker, log.read())
