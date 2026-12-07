"""Training text, markers and masks from the chat template (fake ChatML tokenizer; the real template is only on your PC)."""

from __future__ import annotations

import os
import tempfile

from django.test import SimpleTestCase

from ai.training.trainer import render

from ai.training.tests.fakes import FakeTokenizer, messages, write_jsonl

TOOLS = [{"type": "function", "function": {"name": "app_data_query"}}]


def trained_spans(text: str, user_marker: str, assistant_marker: str) -> list[str]:
    """What train_on_responses_only keeps: the text after each assistant marker up to the next user marker."""
    spans = []
    for part in text.split(assistant_marker)[1:]:
        spans.append(part.split(user_marker)[0])
    return spans


class MarkerTest(SimpleTestCase):
    def test_markers_come_from_the_template_for_both_thinking_modes(self):
        for thinking in (True, False):
            self.assertEqual(render.find_markers(FakeTokenizer(), thinking), ("<|im_start|>user\n", "<|im_start|>assistant\n"))

    def test_a_reasoning_effort_block_in_front_of_the_conversation_is_not_part_of_the_user_marker(self):
        self.assertEqual(render.find_markers(FakeTokenizer(effort=True), True), ("<|im_start|>user\n", "<|im_start|>assistant\n"))
        tok = FakeTokenizer(effort=True)
        text = tok.apply_chat_template(messages(), tools=TOOLS, enable_thinking=True)
        users, assistant = render.find_markers(tok, True)
        spans = "".join(trained_spans(text, users, assistant))
        self.assertIn("You have 6 goal records.", spans)
        self.assertNotIn("Reasoning effort", spans)

    def test_the_assistant_marker_never_includes_a_think_block_that_only_some_turns_have(self):
        self.assertEqual(render.find_markers(FakeTokenizer(probe_think=True), True), ("<|im_start|>user\n", "<|im_start|>assistant\n"))

    def test_the_marker_is_found_in_real_rendered_examples(self):
        tok = FakeTokenizer(probe_think=True)
        text = tok.apply_chat_template(messages(), tools=TOOLS, enable_thinking=True)
        _, assistant = render.find_markers(tok, True)
        self.assertEqual(render.marker_coverage(tok, [text, "no marker here"], assistant), 1)

    def test_the_marker_stops_before_a_line_break_that_merges_with_the_next_one_inside_the_think_block(self):
        tok = FakeTokenizer(think_all=True)
        user, assistant = render.find_markers(tok, True)
        self.assertEqual(assistant, "<|im_start|>assistant\n<think>")   # not "...<think>\n": in a real line "\n\n" is one token
        text = tok.apply_chat_template(messages(), tools=TOOLS, enable_thinking=True)
        self.assertEqual(render.marker_coverage(tok, [text], assistant), 1)
        self.assertEqual(render.marker_coverage(tok, [text], "<|im_start|>assistant\n<think>\n"), 0)

    def test_a_template_without_clear_markers_is_refused(self):
        with self.assertRaises(ValueError):
            render.find_markers(FakeTokenizer(broken=True), False)

    def test_only_assistant_turns_are_trained(self):
        tok = FakeTokenizer()
        text = tok.apply_chat_template(messages(), tools=TOOLS, enable_thinking=False)
        users, assistant = render.find_markers(tok, False)
        spans = "".join(trained_spans(text, users, assistant))
        self.assertIn("<tool_call>app_data_query", spans)       # the investigation step is learned
        self.assertIn("You have 6 goal records.", spans)        # and the answer
        self.assertNotIn("SYSTEM RULES", spans)                 # not the system prompt
        self.assertNotIn("How many goal records", spans)        # not the question
        self.assertNotIn("<tool_response>", spans)              # not the tool results


class RenderFileTest(SimpleTestCase):
    def test_counts_kept_too_long_and_unreadable_lines(self):
        path = os.path.join(tempfile.mkdtemp(), "t.jsonl")
        long = messages(result="word " * 400)
        write_jsonl(path, [{"messages": messages(), "tools": TOOLS}, {"messages": long, "tools": TOOLS}, "not json", '{"nomessages": 1}', ""])
        texts, stats = render.render_file(path, FakeTokenizer(), 200, False)
        self.assertEqual((len(texts), stats["lines"], stats["kept"], stats["too_long"], stats["unreadable"]), (1, 4, 1, 1, 2))
        self.assertGreater(stats["max_tokens"], 400)

    def test_tools_and_tool_calls_are_rendered_by_the_template(self):
        path = os.path.join(tempfile.mkdtemp(), "t.jsonl")
        write_jsonl(path, [{"messages": messages(), "tools": TOOLS}])
        text = render.render_file(path, FakeTokenizer(), 1000, False)[0][0]
        self.assertIn("TOOLS", text)
        self.assertIn('<tool_call>app_data_query {"model": "Goal"}</tool_call>', text)

    def test_stats_file_is_written(self):
        folder = tempfile.mkdtemp()
        self.assertTrue(os.path.exists(render.write_stats({"kept": 1}, folder)))
