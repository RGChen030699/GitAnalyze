"""F4/F7: "made for skills/rules" — repos whose whole purpose is agent skills or rules files."""

from typing import Any

import pytest
from ai_capabilities.purpose import made_for_skills


def panel(skills: int = 0, agent_files: int = 0) -> dict[str, Any]:
    return {
        "has_ai": bool(skills or agent_files),
        "skills": [{"path": f"s{i}/SKILL.md"} for i in range(skills)],
        "agent_files": [{"path": "CLAUDE.md"} for _ in range(agent_files)],
    }


@pytest.mark.parametrize(
    ("full_name", "description", "found"),
    [
        (
            "mattpocock/skills",
            "Skills for Real Engineers. Straight from my .agents directory.",
            panel(40, 2),
        ),
        ("anthropics/skills", "Public repository for Agent Skills", panel(19)),
        (
            "blader/humanizer",
            "Agent skill that removes signs of AI-generated writing from text",
            panel(1, 1),
        ),
        (
            "Nutlope/hallmark",
            "Anti-AI-slop design skill for Claude Code, Cursor, and Codex.",
            panel(1, 1),
        ),
        ("vercel-labs/agent-skills", "Vercel's official collection of agent skills", panel(9, 7)),
        (
            "obra/superpowers",
            "An agentic skills framework & software development methodology.",
            panel(15, 2),
        ),
        ("android/skills", None, panel(42)),
    ],
)
def test_skill_repos_count(full_name: str, description: str | None, found: dict[str, Any]) -> None:
    assert made_for_skills(full_name, description, found) is True


def test_a_rules_file_repo_counts_by_its_claude_md() -> None:
    description = (
        "A single CLAUDE.md file to improve Claude Code behavior, derived from Andrej Karpathy"
    )
    assert made_for_skills("someone/karpathy-guidelines", description, panel(0, 2)) is True


def test_a_cursor_rules_collection_counts_by_its_name() -> None:
    assert made_for_skills("someone/awesome-cursorrules", "Curated list", panel(0, 3)) is True


@pytest.mark.parametrize(
    ("full_name", "description", "found"),
    [
        # Frameworks that ship skills for their own contributors.
        ("react/react", "The library for web and native user interfaces.", panel(13)),
        ("microsoft/vscode", "Visual Studio Code", panel(86)),
        # Platforms and apps that list skills as one feature among many.
        (
            "langgenius/dify",
            "Build Agentic workflows, RAG pipelines, with rich AI model support",
            panel(8, 12),
        ),
        (
            "Shubhamsaboo/awesome-llm-apps",
            "100+ AI Agents, Agent Skills and RAG Apps - Free.",
            panel(10, 2),
        ),
        (
            "affaan-m/ECC",
            "The agent harness performance optimization system. Skills, instincts.",
            panel(100),
        ),
        (
            "Chalarangelo/30-seconds-of-code",
            "Coding articles to level up your development skills",
            panel(0, 1),
        ),
        # Says skills, but the scan found no skill files, only agent setup files.
        ("IvanMurzak/Unity-MCP", "AI Skills, MCP Tools, and CLI for Unity Engine.", panel(0, 22)),
        # Named like a skill repo, but nothing was found in it.
        ("someone/skills", "Skills for everything", panel()),
    ],
)
def test_other_repos_do_not(full_name: str, description: str | None, found: dict[str, Any]) -> None:
    assert made_for_skills(full_name, description, found) is False


def test_unscanned_repos_are_unknown() -> None:
    assert made_for_skills("mattpocock/skills", "Skills for Real Engineers.", None) is None
