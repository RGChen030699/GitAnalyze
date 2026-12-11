"""F4/F7: is a repository made for agent skills or rules files, not just carrying some?

Many frameworks ship skills for their own contributors (react, vscode), and many platforms list
skills as one feature among many. A repository counts only when the scan found skills, or a rules
file it is about, and its name or the start of its description says skills or rules.
"""

import re
from typing import Any

NAME_WORDS = re.compile(r"skill|rules", re.IGNORECASE)
# The description must lead with it: "Skills for…", "Agent skill that…", "Vercel's official
# collection of agent skills", "A single CLAUDE.md file…". A list such as "Agents, Skills and
# Apps" or a long lead-in such as "The agent harness … system. Skills" does not count.
LEAD_PHRASE = re.compile(
    r"^(?:an?|the|\w+'s(?: official)?)?\s*(?:[\w./&-]+\s+){0,4}?"
    r"(?:skills?|skillset|rules|claude\.md|agents\.md)\b",
    re.IGNORECASE,
)
RULES_WORDS = re.compile(r"claude\.md|agents\.md|cursor ?rules|\brules\b", re.IGNORECASE)


def made_for_skills(
    full_name: str, description: str | None, panel: dict[str, Any] | None
) -> bool | None:
    """None until the repository's AI capabilities have been scanned."""
    if panel is None:
        return None
    name = full_name.split("/")[-1]
    text = description or ""
    skills = len(panel.get("skills") or [])
    agent_files = len(panel.get("agent_files") or [])
    has_rules = agent_files > 0 and bool(RULES_WORDS.search(f"{name} {text}"))
    if not skills and not has_rules:
        return False
    return bool(NAME_WORDS.search(name) or LEAD_PHRASE.match(text))
