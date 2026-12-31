#!/usr/bin/env python3
"""
Static Red-Team CI Linter (v2.0 — 11 Strict Gates) for xinchi-koubo-skills.

Implements 11 blocking gates:
  Gate 1: Zero broken Markdown links & zero ghost backtick references (.md/.zip).
  Gate 2: Full L1 -> L2 -> L3 reachability, zero orphan L2 cards, zero NN_ prefix collisions.
  Gate 3: L0/L1/L2 size budgets (strict-l2: L2 1100..1800, S1 SKILL<=3500, S2 SKILL<=3000, L1<=2800),
          valid SKILL.md YAML frontmatter, unique Canary in every L2, ZERO Canary leak into L1/SKILL.
  Gate 4: Zero external plugin / legacy agent / YAML hijack poison (including full avatar-* filenames & text).
  Gate 5: Zero positive vague fabrics ("混纺"/"涤棉") and zero mechanical-replace grammar wrecks.
  Gate 6: Zero legacy 9:16 head default, zero L3 "真实用户画幅优先于默认" & obsolete 9-grid expression leaks.
  Gate 7: examples/ hygiene (0 flat light, 0 cross-prompt refs, 0 non-standard bg, 0 internal token leaks).
  Gate 8: Deterministic exit code (0 = clean pass, 1 = one or more gate errors).
  Gate 9: Deep L3 hygiene — 9A legacy CLI/V1~V2.5/JSON protocol ban; 9B source-id/SHA/.docx/《*.zip》 ban;
          9C L3 rule-drift ban (至少两处点缀/饰品, approved_exception, 伊阿宋).
  Gate 10: L2 -> L3 context-explosion guard — any L3 file >4000 chars referenced from L2 MUST include #Lstart-Lend.
  Gate 11: Studio lighting consistency — unified 5400K across L2 & examples (no 5500K/5600K) and no L2_01 vs L2_08 left/right clash.
  Gate 12: Skill 1 pure bare-face guard — zero unnegated pseudo-makeup triggers (原生裸感/暖玫瑰粉/纤长睫毛/向上微翘/饱满卧蚕/丝缎光泽/下唇微柔光) in Skill 1 SKILL/L1/L2/examples.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from typing import Dict, List, Set

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"

SKILL_CAPS = {
    "人像资产-通用母图": 3500,
    "人像资产-穿着与执行图": 3000,
}
L1_CAP = 2800
L2_MIN = 1100
L2_MAX = 1800
L3_SLICE_THRESHOLD = 4000

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
CANARY_RE = re.compile(r"\*{0,2}Canary\*{0,2}\s*[:：]\s*`?([A-Za-z0-9_\-\u4e00-\u9fff]+)`?")
LINE_RANGE_RE = re.compile(r"#L(\d+)-L(\d+)")

POISON_PATTERNS = [
    (re.compile(r"\$image-prompt-team", re.I), "legacy $image-prompt-team hijack"),
    (re.compile(r"AgentTaskV1", re.I), "legacy AgentTaskV1 protocol hijack"),
    (re.compile(r"dispatcher-signed", re.I), "legacy dispatcher-signed hijack"),
    (re.compile(r"hedgehog-general-image-skill", re.I), "legacy hedgehog-general-image-skill reference"),
    (re.compile(r"character-assets", re.I), "external character-assets dependency"),
    (re.compile(r"ZiChan|Bird-s-Nest", re.I), "external ZiChan/Bird-s-Nest dependency"),
    (re.compile(r"(?<![0-9A-Za-z])avatar-[a-z0-9\-]+(?![0-9A-Za-z])", re.I), "legacy avatar-* agent reference"),
    (re.compile(r"(?<![0-9A-Za-z])character-design(?![0-9A-Za-z])", re.I), "legacy character-design agent reference"),
]

GATE9A_CLI_PROTOCOL = re.compile(
    r"character_project\.py"
    r"|[A-Za-z]+(?:Design|Bible|Context|Pack|Task|Card|Record|Spec|Brief|Manifest|Role)V\d+(?:\.\d+)?"
    r"|\b(?:approve-record|prompt-package|extra-design|ensemble-design|parent_refs|anchor_images"
    r"|design_basis|execution_contract_version|pipeline3|upgrade-pipeline|fidelity_review"
    r"|archive-manifest\.json)\b"
    r"|旧\s*typed|typed\s*(?:生产|任务|快照|分支)|采纳证明|--project-root|--character-id"
)

GATE9B_PROVENANCE = re.compile(
    r"<!--\s*source-id:|revision:\s*[0-9a-f]{40,64}|SHA-?256|来源SHA|当前\s*SHA"
    r"|\.docx\b|《[^》\n]+\.zip》|原ZIP|来源文档名"
)

GATE9C_DRIFT = re.compile(
    r"至少两处.{0,4}(?:点缀|饰品)|确保至少两处点缀|(?<![0-9A-Za-z])approved_exception(?![0-9A-Za-z])|(?<![0-9A-Za-z])reference_attire_basis(?![0-9A-Za-z])|伊阿宋"
)

GATE6_L3_CONFLICT = re.compile(
    r"真实用户画幅优先于默认|真实用户画幅覆盖|表情九宫格|9/16\s*格表情表"
)

GRAMMAR_WRECK_RE = re.compile(r"具体织物（如纯棉|[涤棉毛]精纺纯棉")

GATE12_PSEUDO_MAKEUP = re.compile(
    r"原生裸感|少女裸感|暖玫瑰粉|暖玫瑰裸棕|淡裸粉柔润|浅嫩粉水润唇|原生纤长睫毛|向上微翘|饱满卧蚕|健康水润|丝缎光泽"
)

NEGATIVE_FABRIC_CUES = (
    "禁", "严禁", "不要", "不得", "不可", "避免", "勿用", "拒绝", "绝不", "不能",
    "非混纺", "不写", "别写", "取代", "替代", "淘汰", "禁止", "反例", "错误",
    "误区", "模糊", "0 混纺", "0混纺", "零混纺", "红线", "×", "❌",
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
        for c in (
            (source.parent / clean).resolve(),
            (skill_dir / clean).resolve(),
            (REPO_ROOT / clean).resolve(),
        ):
            if c.exists():
                return c
        return (source.parent / clean).resolve()

    def check_yaml_frontmatter(self, skill_md: pathlib.Path, txt: str) -> None:
        if not txt.startswith("---\n"):
            self.err(3, f"{self.rel(skill_md)}: missing YAML frontmatter opening '---'")
            return
        parts = txt.split("---", 2)
        if len(parts) < 3:
            self.err(3, f"{self.rel(skill_md)}: unclosed YAML frontmatter")
            return
        fm = parts[1]
        if not re.search(r"^name:\s*\S+", fm, re.M):
            self.err(3, f"{self.rel(skill_md)}: YAML frontmatter missing 'name:'")
        if not re.search(r"^description:\s*\S+", fm, re.M):
            self.err(3, f"{self.rel(skill_md)}: YAML frontmatter missing 'description:'")

    def check_skill(self, skill_dir: pathlib.Path) -> None:
        skill_name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        routing_md = skill_dir / "ROUTING_INDEX.md"
        cards_dir = skill_dir / "references" / "cards"
        l3_dir = skill_dir / "references" / "knowledge" / "L3_archive"
        examples_dir = skill_dir / "examples"

        for req, label in ((skill_md, "SKILL.md"), (routing_md, "ROUTING_INDEX.md"), (cards_dir, "references/cards/"), (l3_dir, "L3_archive/")):
            if not req.exists():
                self.err(2, f"{skill_name}: missing {label}")
                return

        skill_text = skill_md.read_text(encoding="utf-8")
        routing_text = routing_md.read_text(encoding="utf-8")
        self.check_yaml_frontmatter(skill_md, skill_text)

        # Gate 3: budgets
        skill_cap = SKILL_CAPS.get(skill_name, 3500)
        if len(skill_text) > skill_cap:
            (self.err if self.strict_l2 else self.warn)(3, f"{self.rel(skill_md)}: {len(skill_text)} chars exceeds cap {skill_cap}")
        if len(routing_text) > L1_CAP:
            (self.err if self.strict_l2 else self.warn)(3, f"{self.rel(routing_md)}: {len(routing_text)} chars exceeds cap {L1_CAP}")

        l2_cards = sorted(cards_dir.glob("L2_*.md"))
        if not l2_cards:
            self.err(2, f"{skill_name}: no L2_*.md cards found")

        canaries: Dict[pathlib.Path, str] = {}
        l2_texts: Dict[pathlib.Path, str] = {}
        for card in l2_cards:
            txt = card.read_text(encoding="utf-8")
            l2_texts[card] = txt
            if len(txt) < L2_MIN:
                (self.err if self.strict_l2 else self.warn)(3, f"{self.rel(card)}: {len(txt)} chars < min {L2_MIN}")
            elif len(txt) > L2_MAX:
                (self.err if self.strict_l2 else self.warn)(3, f"{self.rel(card)}: {len(txt)} chars > max {L2_MAX}")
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

        seen_stamps: Set[str] = set()
        for card, stamp in canaries.items():
            if stamp in seen_stamps:
                self.err(3, f"{self.rel(card)}: duplicate Canary stamp '{stamp}'")
            seen_stamps.add(stamp)

        # Gate 2: L1 -> L2 & L3 reachability
        for card in l2_cards:
            if card.name not in routing_text:
                self.err(2, f"{skill_name}: orphan L2 card not referenced in ROUTING_INDEX.md -> {card.name}")

        l3_top_dirs = sorted([d for d in l3_dir.iterdir() if d.is_dir()])
        prefix_map: Dict[str, List[str]] = {}
        for d in l3_top_dirs:
            pm = re.match(r"^(\d+)_", d.name)
            if pm:
                prefix_map.setdefault(pm.group(1), []).append(d.name)
        for prefix, names in prefix_map.items():
            if len(names) > 1:
                self.err(2, f"{skill_name}: duplicate NN_ directory prefix '{prefix}_' in L3_archive: {names}")

        know_dir = skill_dir / "references" / "knowledge"
        stray_dirs = [d.name for d in know_dir.iterdir() if d.is_dir() and d.name != "L3_archive"]
        if stray_dirs:
            self.err(2, f"{skill_name}: stray directories outside L3_archive: {stray_dirs}")

        all_l2_concat = "\n".join(l2_texts.values()) + "\n" + routing_text
        for d in l3_top_dirs:
            if d.name not in all_l2_concat:
                self.err(2, f"{skill_name}: L3 top-level domain unreachable from L1/L2 -> {d.name}")

        # Gate 10: L2 -> L3 >4000-char #L line-range guard
        for card, txt in l2_texts.items():
            # 1) Markdown links to L3_archive
            for m in MD_LINK_RE.finditer(txt):
                raw_target = m.group(1).strip()
                if "L3_archive" not in raw_target:
                    continue
                resolved = self.resolve_path(card, raw_target, skill_dir)
                if resolved and resolved.exists() and resolved.is_file():
                    t_text = resolved.read_text(encoding="utf-8")
                    if len(t_text) > L3_SLICE_THRESHOLD:
                        lm = LINE_RANGE_RE.search(raw_target)
                        if not lm:
                            self.err(10, f"{self.rel(card)}: link to >4k L3 ({resolved.name}, {len(t_text)}c) missing #Lstart-Lend anchor")
                        else:
                            s_ln, e_ln = int(lm.group(1)), int(lm.group(2))
                            max_ln = len(t_text.splitlines())
                            if s_ln < 1 or e_ln > max_ln or s_ln >= e_ln:
                                self.err(10, f"{self.rel(card)}: invalid #L{s_ln}-L{e_ln} for {resolved.name} (file has {max_ln} lines)")
            # 2) Same-directory backtick mentions like `03_非洲人种骨相.md#L13-L33`
            for m in BACKTICK_RE.finditer(txt):
                tok = m.group(1).strip()
                if ".md" not in tok or any(ch in tok for ch in (" ", "*", "<", ">", "{", "}", "|")):
                    continue
                fname = tok.split("#", 1)[0].split("/")[-1]
                if fname in ("SKILL.md", "README.md", "ROUTING_INDEX.md") or fname.startswith("L2_"):
                    continue
                matches = list(l3_dir.rglob(fname))
                if len(matches) == 1:
                    t_text = matches[0].read_text(encoding="utf-8")
                    if len(t_text) > L3_SLICE_THRESHOLD:
                        lm = LINE_RANGE_RE.search(tok)
                        if not lm:
                            self.err(10, f"{self.rel(card)}: backtick ref to >4k L3 `{tok}` ({len(t_text)}c) missing #Lstart-Lend")
                        else:
                            s_ln, e_ln = int(lm.group(1)), int(lm.group(2))
                            max_ln = len(t_text.splitlines())
                            if s_ln < 1 or e_ln > max_ln or s_ln >= e_ln:
                                self.err(10, f"{self.rel(card)}: invalid #L{s_ln}-L{e_ln} for `{fname}` (file has {max_ln} lines)")

        # Gate 11: Studio lighting consistency across L2 cards & examples
        if skill_name == "人像资产-通用母图":
            c1 = (cards_dir / "L2_01_母图画幅取景光场与提示词净化.md").read_text(encoding="utf-8")
            c8 = (cards_dir / "L2_08_子步骤B全身身体模卡五组比例.md").read_text(encoding="utf-8")
            c1_left = bool(re.search(r"偏左(?:侧)?(?:约)?25", c1))
            c1_right = bool(re.search(r"偏右(?:侧)?(?:约)?25", c1))
            c8_left = bool(re.search(r"偏左(?:侧)?(?:约)?25", c8))
            c8_right = bool(re.search(r"偏右(?:侧)?(?:约)?25", c8))
            if (c1_left and c8_right and not c8_left) or (c1_right and c8_left and not c8_right):
                self.err(11, f"{skill_name}: L2_01 and L2_08 key-light left/right directions contradict each other")

        # Walk ALL markdown files
        for md in sorted(skill_dir.rglob("*.md")):
            txt = md.read_text(encoding="utf-8")
            rel_md = self.rel(md)
            is_in_l3 = l3_dir in md.parents
            is_in_cards = cards_dir in md.parents
            is_in_examples = examples_dir in md.parents

            # Gate 4 filename check
            if re.search(r"avatar-[a-z0-9\-]+", md.name, re.I):
                self.err(4, f"{rel_md}: legacy avatar-* filename")

            # Gate 1A: Markdown links
            for m in MD_LINK_RE.finditer(txt):
                raw_target = m.group(1).strip()
                resolved = self.resolve_path(md, raw_target, skill_dir)
                if resolved is not None and not resolved.exists():
                    self.err(1, f"{rel_md}: broken markdown link ({raw_target})")

            # Gate 1B: Ghost backtick references
            for m in BACKTICK_RE.finditer(txt):
                token = m.group(1).strip()
                if any(ch in token for ch in ("*", "<", ">", "{", "}", "|", " ", "$", ":")):
                    continue
                base_tok = token.split("#", 1)[0]
                if base_tok.endswith((".md", ".zip")):
                    if base_tok in ("SKILL.md", "README.md", "ROUTING_INDEX.md"):
                        continue
                    if "/" in base_tok:
                        resolved = self.resolve_path(md, base_tok, skill_dir)
                        if resolved is not None and not resolved.exists():
                            self.err(1, f"{rel_md}: ghost backtick path `{token}`")
                    else:
                        if not list(skill_dir.rglob(base_tok)):
                            self.err(1, f"{rel_md}: ghost backtick filename `{token}` (not found in skill)")

            # Gate 4: Poison & unexpected YAML frontmatter
            if is_in_l3 or is_in_cards:
                if txt.startswith("---\n") or txt.startswith("---\r\n"):
                    self.err(4, f"{rel_md}: unexpected YAML frontmatter in L2/L3 file")
            for pat, desc in POISON_PATTERNS:
                if pat.search(txt):
                    self.err(4, f"{rel_md}: contains {desc}")

            # Gate 5: Banned vague fabrics & grammar wrecks
            for lineno, line in enumerate(txt.splitlines(), 1):
                if GRAMMAR_WRECK_RE.search(line):
                    self.err(5, f"{rel_md}:L{lineno}: mechanical-replace grammar wreck -> {line.strip()[:80]}")
                for bad_fab in ("混纺", "涤棉"):
                    if bad_fab in line and not any(cue in line for cue in NEGATIVE_FABRIC_CUES):
                        self.err(5, f"{rel_md}:L{lineno}: positive/unnegated vague fabric '{bad_fab}' -> {line.strip()[:80]}")

            # Gate 6: Aspect ratio & obsolete 9-grid
            if skill_name == "人像资产-通用母图" and (md == skill_md or md == routing_md or is_in_cards):
                for lineno, line in enumerate(txt.splitlines(), 1):
                    if "9:16" in line:
                        allowed_916 = ("全身", "子步骤", "模卡", "四格", "穿着", "执行图", "禁", "不要", "不得", "不给", "非", "仅", "STEP_B", "9x16", "纠偏", "口头", "覆写")
                        if not any(k in line for k in allowed_916):
                            self.err(6, f"{rel_md}:L{lineno}: suspicious 9:16 mention -> {line.strip()[:80]}")
            if is_in_l3:
                for lineno, line in enumerate(txt.splitlines(), 1):
                    m6 = GATE6_L3_CONFLICT.search(line)
                    if m6:
                        self.err(6, f"{rel_md}:L{lineno}: obsolete/conflicting L3 rule '{m6.group(0)}'")

            # Gate 7: examples/ hygiene
            if is_in_examples:
                for pat, desc in EXAMPLE_ANTI_PATTERNS:
                    if pat.search(txt):
                        self.err(7, f"{rel_md}: {desc}")
                for block in re.findall(r"```text\n(.*?)```", txt, re.S):
                    for bad in ("L0", "L1", "L2_", "L3_", "Canary", "ROUTING_INDEX"):
                        if bad in block:
                            self.err(7, f"{rel_md}: internal token '{bad}' leaked into copyable ```text block")

            # Gate 9: Deep L3 hygiene
            if is_in_l3:
                for lineno, line in enumerate(txt.splitlines(), 1):
                    m9a = GATE9A_CLI_PROTOCOL.search(line)
                    if m9a:
                        self.err(9, f"{rel_md}:L{lineno}: legacy CLI/JSON/typed protocol '{m9a.group(0)}'")
                    m9b = GATE9B_PROVENANCE.search(line)
                    if m9b:
                        self.err(9, f"{rel_md}:L{lineno}: legacy provenance/SHA/zip/docx '{m9b.group(0)}'")
                    m9c = GATE9C_DRIFT.search(line)
                    if m9c:
                        self.err(9, f"{rel_md}:L{lineno}: L3 rule drift '{m9c.group(0)}'")

            # Gate 11: 5400K color-temp consistency in L2 & examples (ASCII boundary safe for CJK)
            if is_in_cards or is_in_examples:
                for lineno, line in enumerate(txt.splitlines(), 1):
                    if re.search(r"(?<![0-9A-Za-z])5[56]00K(?![0-9A-Za-z])", line):
                        self.err(11, f"{rel_md}:L{lineno}: drifted color temp (use 5400K) -> {line.strip()[:80]}")

            # Gate 12: Skill 1 anti-pseudo-makeup trigger guard (pure bare-face enforcement)
            if skill_name == "人像资产-通用母图" and (md == skill_md or md == routing_md or is_in_cards or is_in_examples):
                for lineno, line in enumerate(txt.splitlines(), 1):
                    m12 = GATE12_PSEUDO_MAKEUP.search(line)
                    if m12 and not any(cue in line for cue in NEGATIVE_FABRIC_CUES):
                        self.err(12, f"{rel_md}:L{lineno}: unnegated pseudo-makeup trigger '{m12.group(0)}' in Skill 1 -> {line.strip()[:80]}")

    def run(self) -> int:
        if not SKILLS_DIR.exists():
            self.err(2, f"skills directory not found at {SKILLS_DIR}")
            return 1

        skill_dirs = sorted([d for d in SKILLS_DIR.iterdir() if d.is_dir()])
        for sdir in skill_dirs:
            self.check_skill(sdir)

        print(f"Audited {len(skill_dirs)} skills in {self.rel(SKILLS_DIR)} (12 gates, strict_l2={self.strict_l2})")
        print(f"Errors: {len(self.errors)} | Warnings: {len(self.warnings)}")
        for e in self.errors:
            print(e)
        for w in self.warnings:
            print(w)
        return 1 if self.errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="11-gate Static CI linter for xinchi-koubo-skills")
    parser.add_argument("--strict-l2", action="store_true", help="Treat L0/L1/L2 char budgets as blocking errors")
    args = parser.parse_args()
    auditor = Auditor(strict_l2=args.strict_l2)
    return auditor.run()


if __name__ == "__main__":
    sys.exit(main())
