"""UserPromptSubmit hook: route every prompt and hand the agent a short hint.

Claude Code pipes the hook payload as JSON on stdin; whatever this prints is
added to the agent's context before it answers. The hint is the router's own
decision, compressed to a few lines, so the agent does not load the router
skill on every turn. The hook must never block a prompt: any failure prints
nothing and exits 0.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any, Dict, Optional

from .execution_modes import route_execution

FRAMEWORK_ROOT = Path(__file__).resolve().parents[2]
ROUTER_SKILL = FRAMEWORK_ROOT / "skills" / "agent-framework-router" / "SKILL.md"

PRECEDENCE = (
    "Precedencia: workflow ou skill do projeto (CLAUDE.md, AGENTS.md, .claude/skills) "
    "> skill do framework > skill equivalente de plugin "
    "(ex.: brainstorm-lab antes de superpowers:brainstorming). "
    "Pergunta pura ou conversa: responda direto, sem rotear."
)


def _asset_name(asset: str) -> str:
    parts = asset.split("/")
    if len(parts) == 3 and parts[0] == "skills" and parts[2] == "SKILL.md":
        return parts[1]
    return asset


def build_hint(prompt: str) -> Optional[str]:
    """Return the hint for ``prompt``, or None when routing does not apply."""

    text = prompt.strip()
    # A slash command already names the skill; routing on top would compete with it.
    if not text or text.startswith("/"):
        return None
    decision: Dict[str, Any] = route_execution(text)
    head = "agent-framework-router (auto, hook; nao invoque a skill de novo): modo `{}`".format(
        decision["selected_mode"]
    )
    lines = []
    if decision.get("category_file"):
        lines.append("{} | categoria `{}`.".format(head, decision["category"]))
        lines.append(
            "Leia so {} e escolha 1-4 skills da tabela dele.".format(
                FRAMEWORK_ROOT / decision["category_file"]
            )
        )
    else:
        lines.append("{} | nenhuma categoria casou por palavra-chave.".format(head))
        lines.append(
            "Se for tarefa, escolha a categoria pela tabela de {}.".format(ROUTER_SKILL)
        )
    assets = [_asset_name(asset) for asset in decision.get("assets_selected", [])]
    if assets:
        lines.append("Assets do modo e pisos: {}.".format(", ".join(assets)))
    if decision.get("risk_factors"):
        lines.append(
            "Dano grave possivel ({}): recomende --critical ao usuario, nao escale sozinho.".format(
                ", ".join(decision["risk_factors"])
            )
        )
    lines.append(PRECEDENCE)
    return "\n".join(lines)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        hint = build_hint(str(payload.get("prompt", "")))
    except Exception:  # never block the user's prompt
        return 0
    if hint:
        print(hint)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
