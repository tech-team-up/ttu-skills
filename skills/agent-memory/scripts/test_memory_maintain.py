"""Tests for memory_maintain.py. Run from this folder: python3 -m unittest test_memory_maintain -v"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("memory_maintain", HERE / "memory_maintain.py")
mm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mm)

SKILL = """# Repair desk

Repairs are booked through a script. Run /opt/tools/desk_router.py with the desk_router config,
then check that bench@example.com receives the ticket. The statuses Blue Tag and Green Tag are
applied, reference KZQ7, price $12.40 since 3 March 2026.

- Parcels ship to the EU only and cost $5.50 each.
- Back up prod-db2 first.
- Reminders go out at 9 am.
"""
LEAD = "Repairs are booked through a script."
SHARED = ("Run /opt/tools/desk_router.py with the desk_router config, then check that bench@example.com receives "
          "the ticket. The statuses Blue Tag and Green Tag are applied, reference KZQ7, price $12.40 since 3 March 2026.")
COVERED = LEAD + " " + SHARED + " Parcels ship to the EU only and cost $5.50 each. Back up prod-db2 first."
UNCOVERED = ("Refunds go to the refunds desk. They use /opt/tools/refund_tool.py and the refund_queue, reaching "
             "owner@private.example.org. " + "Refunds go to the refunds desk. " * 20)


def run(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            code = mm.main([str(a) for a in args])
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return code, buf.getvalue()


class MaintainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "skills" / "repairs").mkdir(parents=True)
        self.skill = self.tmp / "skills" / "repairs" / "SKILL.md"
        self.skill.write_text(SKILL)
        self.mem = self.tmp / "MEMORY.md"
        self.bk = self.tmp / "bk"

    def make(self, *entries):
        self.mem.write_text("\n§\n".join(entries) + "\n")
        return self.mem.read_text()

    def go(self, *extra):
        # Limit = current size, so the store is always at 100% and every check runs.
        size = max(len(self.mem.read_text()), 1)
        return run(self.mem, "--skills", self.tmp / "skills", "--limit", size, "--sep", "§", "--oversized", 200, *extra)

    def test_report_only_writes_nothing(self):
        before = self.make(COVERED, "Short fact.")
        code, out = self.go()
        self.assertEqual(code, 0)
        self.assertIn("CANDIDATE 0", out)
        self.assertEqual(self.mem.read_text(), before)
        self.assertFalse(self.bk.exists())

    def test_apply_compresses_backs_up_and_keeps_the_rest_byte_for_byte(self):
        before = self.make("  Leading spaces kept.  ", COVERED, UNCOVERED)
        code, out = self.go("--apply", "--confirm", "1:" + mm.entry_id(COVERED), "--backup-dir", self.bk)
        self.assertEqual(code, 0, out)
        after = self.mem.read_text()
        self.assertIn(LEAD + " Detail: repairs skill.", after)
        self.assertIn("  Leading spaces kept.  ", after)
        self.assertIn(UNCOVERED, after)
        self.assertEqual(len(mm.entries_of(after, "§")), 3)
        backups = list(self.bk.iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), before)
        self.assertEqual(oct(self.bk.stat().st_mode & 0o777), "0o700")

    def test_uncovered_entry_is_kept(self):
        before = self.make(UNCOVERED, "x" * 600)
        code, out = self.go()
        self.assertIn("KEEP", out)
        self.assertNotIn("CANDIDATE", out)
        self.assertEqual(self.mem.read_text(), before)

    def test_any_changed_fact_keeps_the_entry(self):
        # Each changes one fact in a sentence the skill also has. None may be compressed.
        changes = [
            ("Parcels ship to the EU only", "Parcels ship to the UK only"),
            ("cost $5.50 each", "cost $5 each"),
            ("Back up prod-db2 first", "Back up db2 first"),
            ("price $12.40", "price $12.41"),
            ("3 March 2026", "13 March 2026"),
            ("Blue Tag", "Red Tag"),
            ("Parcels ship to the EU only", "Never ship parcels to the EU only"),
            ("Parcels ship to the EU only", "Parcels ship to the eu only"),
            ("bench@example.com", "bench2@example.com"),
            ("Back up prod-db2 first", "Back up prod-db2 last"),
        ]
        for old, new in changes:
            entry = COVERED.replace(old, new)
            self.assertNotEqual(entry, COVERED, old)
            self.make(entry, "y" * 300)
            code, out = self.go()
            self.assertNotIn("CANDIDATE", out, f"{old} -> {new}")

    def test_sentence_inside_a_longer_skill_sentence_is_not_covered(self):
        self.skill.write_text(SKILL + "\nNever ship to the UK only on Sundays.\n")
        entry = LEAD + " " + SHARED + " Ship to the UK only."
        self.make(entry, "y" * 300)
        self.assertNotIn("CANDIDATE", self.go()[1])

    def test_sentences_ignore_wrapping_and_list_markers(self):
        self.assertEqual(mm.sentences("- One thing.\n- Two\n  things here.\n\n1. Three; four: five. Six?"),
                         ["One thing", "Two things here", "Three; four: five", "Six?"])
        self.assertIn("Back up prod-db2 first", mm.sentences(SKILL))

    def test_below_threshold_does_nothing(self):
        self.make(COVERED)
        code, out = run(self.mem, "--skills", self.tmp / "skills", "--limit", 100000, "--sep", "§")
        self.assertIn("Nothing to do", out)

    def test_changed_store_is_refused(self):
        self.make(COVERED, "y" * 300)
        original = mm.shutil.copyfileobj

        def copy_then_change(src, dst):
            original(src, dst)
            self.mem.write_text(self.mem.read_text() + "\n§\nA save that arrived mid-run.\n")
        mm.shutil.copyfileobj = copy_then_change
        try:
            code, _ = self.go("--apply", "--confirm", "0:" + mm.entry_id(COVERED), "--backup-dir", self.bk)
        finally:
            mm.shutil.copyfileobj = original
        self.assertNotEqual(code, 0)
        self.assertIn("A save that arrived mid-run.", self.mem.read_text())

    def test_bad_arguments(self):
        self.make(COVERED)
        self.assertNotEqual(run(self.mem, "--skills", self.tmp, "--limit", 0)[0], 0)
        self.assertNotEqual(self.go("--apply", "--confirm", "0")[0], 0)  # no backup folder

    def test_apply_needs_confirmed_candidate_numbers(self):
        before = self.make(COVERED, UNCOVERED)
        self.assertNotEqual(self.go("--apply", "--backup-dir", self.bk)[0], 0)
        self.assertNotEqual(self.go("--apply", "--confirm", "1", "--backup-dir", self.bk)[0], 0)  # no ID
        self.assertNotEqual(self.go("--apply", "--confirm", "1:" + mm.entry_id(UNCOVERED), "--backup-dir", self.bk)[0], 0)
        self.assertNotEqual(self.go("--apply", "--confirm", "0:" + mm.entry_id("another entry"), "--backup-dir", self.bk)[0], 0)
        self.assertEqual(self.mem.read_text(), before)

    def test_confirmation_cannot_land_on_a_shifted_entry(self):
        other = COVERED.replace(LEAD, "Repairs are booked through a script")  # same facts, different text
        self.make("Short fact.", COVERED, other)
        out = self.go()[1]
        self.assertIn("CANDIDATE 1:" + mm.entry_id(COVERED), out)
        self.make(COVERED, other)  # the first entry was removed after the report
        before = self.mem.read_text()
        code, _ = self.go("--apply", "--confirm", "1:" + mm.entry_id(COVERED), "--backup-dir", self.bk)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.mem.read_text(), before)

    def test_preview_shows_everything_removed(self):
        self.make(COVERED, "y" * 300)
        out = self.go()[1]
        self.assertIn("removes: " + COVERED[len(LEAD):].strip(), out)

    def test_bold_lead_in_and_nested_heading_are_not_plain(self):
        out = self.context_case("**Don't:**\n\n- Run migrate_all.py --force on Fridays.", "Run migrate_all.py --force on Fridays.")
        self.assertNotIn("CANDIDATE", out)
        out = self.context_case("## Pitfalls\n\n### Booking\n\nRun migrate_all.py --force on Fridays.",
                                "Run migrate_all.py --force on Fridays.")
        self.assertNotIn("CANDIDATE", out)

    def test_windows_line_endings_survive(self):
        body = "Short fact.\r\n\u00a7\r\n" + COVERED + "\r\n\u00a7\r\nAnother fact.\r\n"
        self.mem.write_bytes(body.encode("utf-8"))
        code, out = self.go("--apply", "--confirm", "1:" + mm.entry_id(COVERED), "--backup-dir", self.bk)
        self.assertEqual(code, 0, out)
        after = self.mem.read_bytes().decode("utf-8")
        self.assertIn("Short fact.\r\n\u00a7\r\n", after)
        self.assertIn("\r\n\u00a7\r\nAnother fact.\r\n", after)

    def context_case(self, skill_extra, sentence):
        self.skill.write_text(SKILL + "\n" + skill_extra + "\n")
        self.make(LEAD + " " + SHARED + " " + sentence, "y" * 300)
        return self.go()[1]

    def test_split_after_colon_cannot_swap_facts(self):
        self.skill.write_text(SKILL + "\nLeeds Market Street: Closed on Sundays. York Coppergate: Open at 9 am on Sundays.\n")
        self.make(LEAD + " " + SHARED + " Leeds Market Street: Open at 9 am on Sundays. York Coppergate: Closed on Sundays.",
                  "y" * 300)
        self.assertNotIn("CANDIDATE", self.go()[1])

    def test_dont_section_does_not_cover(self):
        out = self.context_case("## Don't\n\n- Run migrate_all.py --force on Fridays.", "Run migrate_all.py --force on Fridays.")
        self.assertNotIn("CANDIDATE", out)

    def test_quoted_wrong_example_does_not_cover(self):
        out = self.context_case("Wrong:\n\n> Send replies from owner@example.com.", "Send replies from owner@example.com.")
        self.assertNotIn("CANDIDATE", out)

    def test_code_block_does_not_cover(self):
        out = self.context_case("Never do this:\n\n```bash\n# Clear it with ./reset_cache.sh --all.\n```",
                                "Clear it with ./reset_cache.sh --all.")
        self.assertNotIn("CANDIDATE", out)

    def test_condition_does_not_cover(self):
        out = self.context_case("If the order is over \u00a3500:\n\n- Ask Dr. Patel to approve it.", "Ask Dr. Patel to approve it.")
        self.assertNotIn("CANDIDATE", out)

    def test_question_does_not_cover_a_statement(self):
        out = self.context_case("Q: Ship orders to Ireland? A: No, not since 2021.", "Ship orders to Ireland.")
        self.assertNotIn("CANDIDATE", out)

    def test_sentences_out_of_order_or_apart_do_not_cover(self):
        self.make(LEAD + " Parcels ship to the EU only and cost $5.50 each. " + SHARED, "y" * 300)
        self.assertNotIn("CANDIDATE", self.go()[1])

    def test_short_entries_are_not_duplicates(self):
        self.assertEqual(mm.likely_duplicates(["Short fact one.", "Short fact two."], 0.45), [])

    def test_pointer_names_the_skill_in_a_categorised_tree(self):
        f = self.tmp / "skills" / "workshop" / "deploy-box" / "references" / "steps.md"
        f.parent.mkdir(parents=True)
        (f.parent.parent / "SKILL.md").write_text("# Deploy box\n")
        f.write_text("steps\n")
        index = mm.SkillIndex(self.tmp / "skills")
        self.assertEqual(index.label(f), "deploy-box skill, references/steps.md")
        self.assertEqual(index.label(f.parent.parent / "SKILL.md"), "deploy-box skill")


if __name__ == "__main__":
    unittest.main()
