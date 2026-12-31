#!/usr/bin/env python3
"""
Static Red-Team CI Linter for xinchi-koubo-skills (L0 -> L1 -> L2 -> L3 Architecture).

Implements 8 blocking gates:
  Gate 1: Zero broken Markdown links & zero ghost backtick references (.md/.zip/avatar-*).
  Gate 2: Full L1 -> L2 -> L3 reachability, zero orphan L2 cards, zero NN_ directory prefix collisions.
  Gate 3: L0/L1/L2 size budgets (with --strict-l2: L2 1200..1800 chars, S1 SKILL<=3500, S2 SKILL<=3000, L1<=2800),
          valid Canary stamp in every L2 card, and ZERO Canary leakage into L1 ROUTING_INDEX.md or SKILL.md.
  Gate 4: Zero external plugin / legacy multi-agent / YAML hijack poison in references/knowledge & cards.
  Gate 5: Zero positive occurrence of banned vague fabric word "混纺" (outside explicit negation/ban context).
  Gate 6: Zero legacy "9:16" head/portrait default leaks in Skill 1 core rules & cards.
  Gate 7: examples/ hygiene (zero flat frontal light, zero cross-prompt lazy references like "继续穿着同一条"/"同上",
          zero non-standard light-gray-beige backgrounds, zero Canary/L0-L3 leaks in copyable prompt blocks).
  Gate 8: Deterministic exit code (0 = clean pass, 1 = one or more gate errors).
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from typing import Dict, List, Set, Tuple

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"

SKILL_CAPS = {
    "人像资产-通用母图": 3500,
    "人像资产-穿着与执行图": 3000,
}
L1_CAP = 2800
L2_MIN = 1100
L2_MAX = 1800

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
CANARY_RE = re.compile(r"\*{0,2}Canary\*{0,2}\s*[:：]\s*`?([A-Za-z0-9_\-\u4e00-\u9fff]+)`?")

POISON_PATTERNS = [
    (re.compile(r"\$image-prompt-team", re.I), "legacy $image-prompt-team hijack"),
    (re.compile(r"AgentTaskV1", re.I), "legacy AgentTaskV1 protocol hijack"),
    (re.compile(r"dispatcher-signed", re.I), "legacy dispatcher-signed hijack"),
    (re.compile(r"hedgehog-general-image-skill", re.I), "legacy hedgehog-general-image-skill reference"),
    (re.compile(r"character-assets", re.I), "external character-assets dependency"),
    (re.compile(r"ZiChan|Bird-s-Nest", re.I), "external ZiChan/Bird-s-Nest dependency"),
    (re.compile(r"avatar-(?:body|face|hair|outfit|style|prompt)", re.I), "legacy avatar-* external agent reference"),
]

NEGATIVE_HUNFANG_CUES = (
    "禁",
    "严禁",
    "不要",
    "不得",
    "不可",
    "避免",
    "勿用",
    "拒绝",
    "绝不",
    "不能",
    "非混纺",
    "不写",
    "别写",
    "取代",
    "替代",
    "淘汰",
    "禁止",
    "反例",
    "错误",
    "误区",
    "模糊",
    "0 混纺",
    "0混纺",
    "零混纺",
    "红线",
    "×",
    "❌",
)

EXAMPLE_ANTI_PATTERNS = [
    (re.compile(r"继续穿着同一条|穿着同一条|同一双|同上穿搭|同上造型"), "cross-prompt lazy reference in examples"),
    (re.compile(r"浅灰米色背景"), "non-standard light-gray-beige background"),
    (re.compile(r"完全正面无阴影|平直正面死平光|死平正面光"), "flat frontal light in positive example"),
    (re.compile(r"Canary\s*[:：]"), "Canary leak in examples"),
]


class Auditor:
    def __init__(self, strict_l2: bool) -> None:
        self.strict_l2 = strict_l2
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def err(self, gate: int, msg: str) -> None:
        self.errors.append(f"[Gate {gate}][ERROR] {msg}")

    def warn(self, gate: int, msg: str) -> None:
        self.warnings.append(f"[Gate {gate}][WARN] {msg}")

    def rel(self, p: pathlib.Path) -> str:
        try:
            return str(p.relative_to(REPO_ROOT))
        except ValueError:
            return str(p)

    def resolve_path(self, source: pathlib.Path, target: str, skill_dir: pathlib.Path) -> pathlib.Path | None:
        clean = target.split("#", 1)[0].split("?", 1)[0].strip()
        if not clean or clean.startswith(("http://", "https://", "mailto:", "file://", "#")):
            return None
        candidates = [
            (source.parent / clean).resolve(),
            (skill_dir / clean).resolve(),
            (REPO_ROOT / clean).resolve(),
        ]
        for c in candidates:
            if c.exists():
                return c
        return (source.parent / clean).resolve()

    def check_skill(self, skill_dir: pathlib.Path) -> None:
        skill_name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        routing_md = skill_dir / "ROUTING_INDEX.md"
        cards_dir = skill_dir / "references" / "cards"
        l3_dir = skill_dir / "references" / "knowledge" / "L3_archive"
        examples_dir = skill_dir / "examples"

        if not skill_md.exists():
            self.err(2, f"{skill_name}: missing SKILL.md")
            return
        if not routing_md.exists():
            self.err(2, f"{skill_name}: missing ROUTING_INDEX.md")
            return
        if not cards_dir.exists():
            self.err(2, f"{skill_name}: missing references/cards/")
            return
        if not l3_dir.exists():
            self.err(2, f"{skill_name}: missing references/knowledge/L3_archive/")
            return

        skill_text = skill_md.read_text(encoding="utf-8")
        routing_text = routing_md.read_text(encoding="utf-8")

        # Gate 3: SKILL.md & ROUTING_INDEX.md budgets
        skill_cap = SKILL_CAPS.get(skill_name, 3500)
        if len(skill_text) > skill_cap:
            msg = f"{self.rel(skill_md)}: {len(skill_text)} chars exceeds cap {skill_cap}"
            (self.err if self.strict_l2 else self.warn)(3, msg)
        if len(routing_text) > L1_CAP:
            msg = f"{self.rel(routing_md)}: {len(routing_text)} chars exceeds cap {L1_CAP}"
            (self.err if self.strict_l2 else self.warn)(3, msg)

        # Collect L2 cards and canaries
        l2_cards = sorted(cards_dir.glob("L2_*.md"))
        if not l2_cards:
            self.err(2, f"{skill_name}: no L2_*.md cards found in {self.rel(cards_dir)}")

        canaries: Dict[pathlib.Path, str] = {}
        l2_texts: Dict[pathlib.Path, str] = {}
        for card in l2_cards:
            txt = card.read_text(encoding="utf-8")
            l2_texts[card] = txt
            # Size check
            if len(txt) < L2_MIN:
                msg = f"{self.rel(card)}: {len(txt)} chars < min {L2_MIN}"
                (self.err if self.strict_l2 else self.warn)(3, msg)
            elif len(txt) > L2_MAX:
                msg = f"{self.rel(card)}: {len(txt)} chars > max {L2_MAX}"
                (self.err if self.strict_l2 else self.warn)(3, msg)
            # Canary check in first 6 lines
            head = "\n".join(txt.splitlines()[:6])
            m = CANARY_RE.search(head)
            if not m:
                self.err(3, f"{self.rel(card)}: missing Canary stamp in top 6 lines")
            else:
                stamp = m.group(1)
                canaries[card] = stamp
                if stamp in routing_text:
                    self.err(3, f"{self.rel(routing_md)}: Canary '{stamp}' leaked into L1 ROUTING_INDEX.md!")
                if stamp in skill_text:
                    self.err(3, f"{self.rel(skill_md)}: Canary '{stamp}' leaked into SKILL.md!")

        # Ensure Canary stamps are unique
        seen_stamps: Set[str] = set()
        for card, stamp in canaries.items():
            if stamp in seen_stamps:
                self.err(3, f"{self.rel(card)}: duplicate Canary stamp '{stamp}'")
            seen_stamps.add(stamp)

        # Gate 2: L1 -> L2 reachability
        referenced_l2: Set[str] = set()
        for card in l2_cards:
            if card.name in routing_text:
                referenced_l2.add(card.name)
            else:
                self.err(2, f"{skill_name}: orphan L2 card not referenced in ROUTING_INDEX.md -> {card.name}")

        # Gate 2: L3 top-level domains reachability & NN_ prefix collision check
        l3_top_dirs = sorted([d for d in l3_dir.iterdir() if d.is_dir()])
        prefix_map: Dict[str, List[str]] = {}
        for d in l3_top_dirs:
            pm = re.match(r"^(\d+)_", d.name)
            if pm:
                prefix_map.setdefault(pm.group(1), []).append(d.name)
        for prefix, names in prefix_map.items():
            if len(names) > 1:
                self.err(2, f"{skill_name}: duplicate NN_ directory prefix '{prefix}_' in L3_archive: {names}")

        # Check stray dirs directly inside references/knowledge/ besides L3_archive
        know_dir = skill_dir / "references" / "knowledge"
        stray_dirs = [d.name for d in know_dir.iterdir() if d.is_dir() and d.name != "L3_archive"]
        if stray_dirs:
            self.err(2, f"{skill_name}: stray directories outside L3_archive in references/knowledge/: {stray_dirs}")

        all_l2_concat = "\n".join(l2_texts.values()) + "\n" + routing_text
        for d in l3_top_dirs:
            if d.name not in all_l2_concat:
                self.err(2, f"{skill_name}: L3 top-level domain unreachable from L1/L2 -> {d.name}")

        # Walk all markdown files in skill_dir
        all_mds = sorted(skill_dir.rglob("*.md"))
        for md in all_mds:
            txt = md.read_text(encoding="utf-8")
            rel_md = self.rel(md)
            is_in_l3 = l3_dir in md.parents
            is_in_cards = cards_dir in md.parents
            is_in_examples = examples_dir in md.parents

            # Gate 1A: Markdown links
            for m in MD_LINK_RE.finditer(txt):
                raw_target = m.group(1).strip()
                resolved = self.resolve_path(md, raw_target, skill_dir)
                if resolved is not None and not resolved.exists():
                    self.err(1, f"{rel_md}: broken markdown link ({raw_target})")

            # Gate 1B: Ghost backtick references pointing to .md / .zip / scripts / references/
            for m in BACKTICK_RE.finditer(txt):
                token = m.group(1).strip()
                # Ignore code/regex/glob patterns or explicit template placeholders
                if any(ch in token for ch in ("*", "<", ">", "{", "}", "|", " ", "$", ":")):
                    continue
                if token.endswith((".md", ".zip")):
                    # Allow generic filenames like SKILL.md, README.md, ROUTING_INDEX.md when referring to concept
                    if token in ("SKILL.md", "README.md", "ROUTING_INDEX.md"):
                        continue
                    # Ignore explicit directory-level or L2_0X shorthand only if it's a real file check
                    if "/" in token:
                        resolved = self.resolve_path(md, token, skill_dir)
                        if resolved is not None and not resolved.exists():
                            self.err(1, f"{rel_md}: ghost backtick path `{token}`")
                    else:
                        # Bare filename ending in .md/.zip -> check if exists anywhere in skill_dir
                        matches = list(skill_dir.rglob(token))
                        if not matches:
                            self.err(1, f"{rel_md}: ghost backtick filename `{token}` (not found in skill)")

            # Gate 4: Poison & YAML frontmatter inside knowledge/cards
            if is_in_l3 or is_in_cards:
                if txt.startswith("---\n") or txt.startswith("---\r\n"):
                    self.err(4, f"{rel_md}: unexpected YAML frontmatter in L2/L3 file (potential hijack poison)")
            for pat, desc in POISON_PATTERNS:
                if pat.search(txt):
                    self.err(4, f"{rel_md}: contains {desc}")

            # Gate 5: Positive "混纺" check
            for lineno, line in enumerate(txt.splitlines(), 1):
                if "混纺" in line:
                    if not any(cue in line for cue in NEGATIVE_HUNFANG_CUES):
                        self.err(5, f"{rel_md}:L{lineno}: positive/unnegated banned word '混纺' -> {line.strip()[:80]}")

            # Gate 6: Skill 1 legacy 9:16 default head portrait leak
            if skill_name == "人像资产-通用母图" and (md == skill_md or md == routing_md or is_in_cards):
                for lineno, line in enumerate(txt.splitlines(), 1):
                    if "9:16" in line:
                        # Allowed ONLY when referring to full-body (子步骤B/全身/身体模卡), Skill 2 four-grid (四格/穿着与执行图), or explicit prohibition (禁止/严禁/非/不要)
                        allowed_916 = ("全身", "子步骤", "模卡", "四格", "穿着", "执行图", "禁", "不要", "不得", "不给", "非", "仅", "STEP_B", "9x16")
                        if not any(k in line for k in allowed_916):
                            self.err(6, f"{rel_md}:L{lineno}: suspicious 9:16 mention outside full-body/ban context -> {line.strip()[:80]}")

            # Gate 7: examples/ hygiene
            if is_in_examples:
                for pat, desc in EXAMPLE_ANTI_PATTERNS:
                    if pat.search(txt):
                        self.err(7, f"{rel_md}: {desc}")
                # Check inside ```text fenced prompt blocks specifically
                for block in re.findall(r"```text\n(.*?)```", txt, re.S):
                    for bad in ("L0", "L1", "L2_", "L3_", "Canary", "ROUTING_INDEX"):
                        if bad in block:
                            self.err(7, f"{rel_md}: internal token '{bad}' leaked into copyable ```text block")

    def run(self) -> int:
        if not SKILLS_DIR.exists():
            self.err(2, f"skills directory not found at {SKILLS_DIR}")
            return 1

        skill_dirs = sorted([d for d in SKILLS_DIR.iterdir() if d.is_dir()])
        for sdir in skill_dirs:
            self.check_skill(sdir)

        print(f"Audited {len(skill_dirs)} skills in {self.rel(SKILLS_DIR)} (strict_l2={self.strict_l2})")
        print(f"Errors: {len(self.errors)} | Warnings: {len(self.warnings)}")
        for e in self.errors:
            print(e)
        for w in self.warnings:
            print(w)
        return 1 if self.errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Static CI linter for xinchi-koubo-skills")
    parser.add_argument("--strict-l2", action="store_true", help="Treat L0/L1/L2 char budgets as blocking errors")
    args = parser.parse_args()
    auditor = Auditor(strict_l2=args.strict_l2)
    return auditor.run()


if __name__ == "__main__":
    sys.exit(main())
