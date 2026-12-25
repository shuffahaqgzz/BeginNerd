"""Static contract checks for Solo Prototype Fast-Track and SKILL.md scanability (P1).

These are offline source checks, NOT runtime behavioral acceptance.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALL_SKILLS = (
    "beginnerd-ask",
    "beginnerd-setup",
    "beginnerd-product",
    "beginnerd-solution",
    "beginnerd-plan",
    "beginnerd-foundation",
    "beginnerd-implement",
    "beginnerd-release",
)


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def plain(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", "")).lower()


class SoloFastTrackAndSkillClarityTests(unittest.TestCase):
    def test_solo_fast_track_documented_and_propagated(self):
        cycles = plain(read("docs/workflows/PHASE-USAGE-CYCLES.md"))
        for phrase in (
            "solo prototype fast-track",
            "cut document ceremony without cutting safety",
            "what fast-track never skips",
            "five-line project safety baseline",
            "all four coding prerequisites before the first code write",
            "sticky grant revocation",
            "separate release authorization",
        ):
            self.assertIn(phrase, cycles)

        best_practices = plain(read("docs/setup/USAGE-BEST-PRACTICES.md"))
        self.assertIn("solo prototype fast-track", best_practices)
        self.assertIn("reduces paperwork only", best_practices)

        for owner in ("beginnerd-ask", "beginnerd-setup"):
            portable = plain(read(f"skills/{owner}/references/usage-cycles.md"))
            self.assertIn("solo prototype fast-track", portable)
            self.assertIn("what fast-track never skips", portable)

    def test_key_skills_surface_solo_fast_track(self):
        for name in ("beginnerd-ask", "beginnerd-product", "beginnerd-solution", "beginnerd-plan"):
            with self.subTest(skill=name):
                self.assertIn("solo prototype fast-track", plain(read(f"skills/{name}/SKILL.md")))

    def test_fast_track_uses_one_eligibility_rule_everywhere(self):
        rule = "one user, local only, no sign-in, no sensitive or payment data and no hosted release"
        for path in (
            "docs/workflows/PHASE-USAGE-CYCLES.md",
            "docs/setup/USAGE-BEST-PRACTICES.md",
            "docs/decisions/BN-DEC-011-SOLO-PROTOTYPE-FAST-TRACK.md",
            "skills/beginnerd-ask/SKILL.md",
            "skills/beginnerd-product/SKILL.md",
            "skills/beginnerd-solution/SKILL.md",
            "skills/beginnerd-plan/SKILL.md",
        ):
            with self.subTest(path=path):
                self.assertIn(rule, plain(read(path)))
        self.assertIn("BN-DEC-011", read("docs/decisions/DECISION-REGISTER.md"))
        implement = plain(read("skills/beginnerd-implement/SKILL.md"))
        self.assertIn("all four prerequisites still apply", implement)

    def test_skill_markdown_avoids_dense_wall_of_text_blocks(self):
        """Keep every single prose/bullet block in SKILL.md scannable (<= 115 words)."""
        max_words_per_block = 115
        for name in ALL_SKILLS:
            text = read(f"skills/{name}/SKILL.md")
            body = text.split("---", 2)[2]
            for idx, line in enumerate(body.splitlines(), start=1):
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                words = len(stripped.split())
                with self.subTest(skill=name, line=idx, words=words):
                    self.assertLessEqual(
                        words,
                        max_words_per_block,
                        f"{name}/SKILL.md line has {words} words (> {max_words_per_block}): {stripped[:80]}...",
                    )


if __name__ == "__main__":
    unittest.main()
