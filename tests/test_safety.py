"""No devices or providers involved: use a recording no-op executor and fake speech."""
import re
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace

import commands
import recognizer as speech
import main


class NoOp:
    def __init__(self):
        self.actions = []
    def execute(self, intent):
        self.actions.append(intent)


def approve(prompt):
    return "CONFIRM " + re.search(r"CONFIRM ([0-9a-f]{6})", prompt).group(1)


class RoutingTests(unittest.TestCase):
    def test_exact_sites_and_aliases(self):
        self.assertEqual(commands.parse_command("open lead code"), commands.Intent("site", "leetcode"))
        self.assertEqual(commands.parse_command("OPEN GITHUB"), commands.Intent("site", "github"))
        for raw in ["don't open github", "open github and close window", "open github; delete files",
                    "publicity", "open https://evil.invalid", "open C:\\Windows\\System32\\cmd.exe",
                    "stop listening to music", "maybe open youtube"]:
            self.assertEqual(commands.parse_command(raw).kind, "unknown")

    def test_named_search_only_and_query_bounds(self):
        self.assertEqual(commands.parse_command("search github repos for FastAPI"),
                         commands.Intent("search", "github repos", "FastAPI"))
        for raw in ["search for confidential", "search internet", "search google for " + "x"*161,
                    "search google for \nsecret", "open github\u202E", 42, "", "x"*241]:
            self.assertIn(commands.parse_command(raw).kind, ("unknown", "blocked"))

    def test_blocked_actions_no_confirmation_or_executor(self):
        no_op = NoOp()
        reader = Mock(return_value="CONFIRM abcdef")
        for raw in ["close chrome", "delete documents", "run code", "execute powershell",
                    "new terminal", "type malicious command", "paste", "screenshot", "format code"]:
            self.assertEqual(commands.parse_command(raw).kind, "blocked")
            commands.handle_command(raw, executor=no_op, confirm_reader=reader, output=Mock())
        self.assertEqual(no_op.actions, [])
        reader.assert_not_called()

    def test_confirmation_required_and_replay_denied(self):
        no_op = NoOp()
        with patch.object(commands.secrets, "token_hex", side_effect=["aaaaaa","bbbbbb","cccccc"]):
            commands.handle_command("open github", executor=no_op, confirm_reader=lambda _: "yes", output=Mock())
            commands.handle_command("open github", executor=no_op, confirm_reader=approve, output=Mock())
            commands.handle_command("open github", executor=no_op, confirm_reader=lambda _: "CONFIRM bbbbbb", output=Mock())
        self.assertEqual(no_op.actions, [commands.Intent("site", "github")])

    def test_expired_cancelled_and_inactive(self):
        no_op = NoOp()
        commands.handle_command("open github", executor=no_op, confirm_reader=approve,
                                clock=Mock(side_effect=[0, 31]), output=Mock())
        commands.handle_command("open github", executor=no_op, confirm_reader=approve,
                                active=lambda: False, output=Mock())
        commands.handle_command("open github", executor=no_op, confirm_reader=Mock(side_effect=EOFError), output=Mock())
        self.assertEqual(no_op.actions, [])

    def test_media_and_local_paths_are_intents_only(self):
        no_op = NoOp()
        for text in ["volume up", "open vs code", "open resume", "open downloads"]:
            commands.handle_command(text, executor=no_op, confirm_reader=approve, output=Mock())
        self.assertEqual([i.kind for i in no_op.actions], ["media", "app", "file", "folder"])
        self.assertFalse(commands.handle_command("exit", executor=no_op, output=Mock()))


class MicrophoneTests(unittest.TestCase):
    def fake(self, text="open GitHub"):
        recognizer = Mock()
        recognizer.listen.return_value = object()
        recognizer.recognize_google.return_value = text
        mic = Mock()
        mic.return_value.__enter__ = Mock(return_value="fake source")
        mic.return_value.__exit__ = Mock(return_value=False)
        module = SimpleNamespace(Recognizer=Mock(return_value=recognizer), Microphone=mic)
        return module, recognizer, mic

    def test_default_never_opens_mic(self):
        module, rec, mic = self.fake()
        self.assertIsNone(speech.listen_once(speech_module=module, output=Mock()))
        mic.assert_not_called()
        module.Recognizer.assert_not_called()

    def test_explicit_mock_capture_is_bounded_and_no_transcript_log(self):
        module, rec, mic = self.fake("open GitHub")
        output = Mock()
        self.assertEqual(speech.listen_once(cloud_consent=True, speech_module=module, output=output),
                         "open GitHub")
        rec.listen.assert_called_once_with("fake source", timeout=4, phrase_time_limit=6)
        self.assertEqual(rec.operation_timeout, 5)
        mic.return_value.__exit__.assert_called_once()
        rec.recognize_google.assert_called_once_with(rec.listen.return_value, language="en-IN")
        self.assertNotIn("open GitHub", str(output.call_args_list))

    def test_cancellation_before_upload(self):
        module, rec, mic = self.fake()
        self.assertIsNone(speech.listen_once(cloud_consent=True, speech_module=module,
                                           active=Mock(side_effect=[True, False]), output=Mock()))
        rec.recognize_google.assert_not_called()

    def test_errors_and_oversized_recognition_fail_closed(self):
        module, rec, mic = self.fake("x"*241)
        self.assertIsNone(speech.listen_once(cloud_consent=True, speech_module=module, output=Mock()))
        rec.listen.side_effect = RuntimeError("synthetic private device details")
        out = Mock()
        self.assertIsNone(speech.listen_once(cloud_consent=True, speech_module=module, output=out))
        self.assertNotIn("synthetic private device details", str(out.call_args_list))
        self.assertEqual(rec.recognize_google.call_count, 1)

    def test_cli_default_rejects_mic_and_not_elevated(self):
        listener = Mock()
        data = iter(["/mic", "exit"])
        main.run_loop(read=lambda _: next(data), output=Mock(), listener=listener, executor=NoOp())
        listener.assert_not_called()

    def test_cli_consent_one_shot_then_revoke(self):
        listener = Mock(return_value="unknown command")
        data = iter(["ENABLE CLOUD SPEECH", "/mic", "/private", "/mic", "exit"])
        main.run_loop(cloud_requested=True, read=lambda _: next(data), output=Mock(),
                      listener=listener, executor=NoOp())
        self.assertEqual(listener.call_count, 1)

    def test_launcher_and_source_no_shell_or_blind_typing(self):
        root = Path(__file__).resolve().parents[1]
        command_source = (root / "commands.py").read_text(encoding="utf-8")
        launcher = (root / "run_assistant.bat").read_text(encoding="utf-8").lower()
        for forbidden in ["os.system(", "subprocess.", "pyautogui.hotkey(", "pyautogui.typewrite("]:
            self.assertNotIn(forbidden, command_source)
        self.assertNotIn("-verb runas", launcher)
        self.assertNotIn("net session", launcher)
        self.assertNotIn("keyboard.add_hotkey", (root / "main.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
