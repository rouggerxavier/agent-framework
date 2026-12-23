from __future__ import annotations

import json
import subprocess
import sys
import unittest

from kernel.runtime.categories import load_categories
from kernel.runtime.execution_modes import route_execution
from kernel.runtime.prompt_hint import build_hint
from tests.helpers import FRAMEWORK_ROOT, router_text

ROUTER = FRAMEWORK_ROOT / "skills" / "agent-framework-router"


class RouterCategoryTests(unittest.TestCase):
    def test_index_lists_every_category_file_and_its_floor(self) -> None:
        core = (ROUTER / "SKILL.md").read_text(encoding="utf-8")
        categories = load_categories()
        self.assertEqual(
            len(list((ROUTER / "categories").glob("*.md"))), len(categories)
        )
        for category in categories:
            with self.subTest(category=category["category"]):
                self.assertIn(category["file"].split("/", 2)[2], core)
                for asset in category["required"]:
                    name = asset.split("/")[1] if asset.startswith("skills/") else asset
                    self.assertIn(name, core)

    def test_every_skill_is_reachable_from_the_router(self) -> None:
        text = router_text()
        for skill in sorted((FRAMEWORK_ROOT / "skills").iterdir()):
            if (skill / "SKILL.md").is_file():
                self.assertIn(skill.name, text, skill.name)

    def test_frontend_request_returns_the_frontend_floor(self) -> None:
        decision = route_execution("Implemente a tela de fornecedores com animacao.")
        self.assertEqual("frontend", decision["category"])
        for asset in (
            "skills/apple-design/SKILL.md",
            "impeccable:impeccable",
            "design-taste-frontend",
        ):
            self.assertIn(asset, decision["assets_selected"])

    def test_agent_request_returns_the_agent_design_rubric(self) -> None:
        decision = route_execution("O chatbot encaminha demais; ajuste o prompt.")
        self.assertEqual("agentes", decision["category"])
        self.assertIn("rubrics/agent-design.md", decision["assets_selected"])

    def test_specific_category_beats_generic_software_on_a_tie(self) -> None:
        decision = route_execution("Corrija o typo no titulo da pagina.")
        self.assertEqual("frontend", decision["category"])

    def test_portuguese_fix_verbs_route_to_software(self) -> None:
        for request in ("Corrige o erro no script.", "Conserta isso, quebrou."):
            with self.subTest(request=request):
                self.assertEqual("software", route_execution(request)["category"])

    def test_reels_render_routes_to_video(self) -> None:
        self.assertEqual("video", route_execution("Renderiza o reels.")["category"])

    def test_video_request_returns_the_easing_floor(self) -> None:
        decision = route_execution("Ajusta o easing da entrada do texto.")
        self.assertEqual("video", decision["category"])
        self.assertIn("skills/motion-easing/SKILL.md", decision["assets_selected"])

    def test_copy_requests_route_to_marketing(self) -> None:
        for request in (
            "Escreve a copy do anúncio da ótica.",
            "Avalia essa copy.",
            "Cria o headline e o CTA da landing page.",
            "Faz um carrossel sobre lente multifocal.",
        ):
            with self.subTest(request=request):
                self.assertEqual("marketing", route_execution(request)["category"])
        self.assertEqual("", route_execution("Copia o arquivo para a pasta.")["category"])

    def test_copy_skills_are_reachable_from_crossing_categories(self) -> None:
        # Ganchos de video caem em video e texto de pagina em frontend: as duas
        # tabelas precisam levar a copy-montar.
        self.assertEqual(
            "video",
            route_execution("Me dá 10 ganchos para um vídeo de 20 segundos.")["category"],
        )
        for name in ("11-marketing", "06-video", "05-frontend"):
            with self.subTest(category=name):
                text = (ROUTER / "categories" / f"{name}.md").read_text(encoding="utf-8")
                self.assertIn("copy-montar", text)

    def test_copy_checker_self_test_passes(self) -> None:
        script = FRAMEWORK_ROOT / "skills" / "copy-avaliar" / "test_checar.py"
        result = subprocess.run(
            [sys.executable, "-B", str(script)],
            cwd=script.parent,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_supabase_and_plugin_requests_route_by_keyword(self) -> None:
        for request, category in (
            ("Cria uma policy de RLS no supabase.", "infra"),
            ("Tem query lenta no postgres.", "infra"),
            ("Atualiza o plugin caveman.", "framework"),
            ("Arruma os meus hooks.", "framework"),
        ):
            with self.subTest(request=request):
                self.assertEqual(category, route_execution(request)["category"])
        # Hook de React nao e manutencao do framework.
        self.assertNotEqual(
            "framework", route_execution("Cria um hook useAuth.")["category"]
        )

    def test_external_skills_are_listed_in_their_categories(self) -> None:
        for skill, files in {
            "| supabase |": ("08-infra", "07-seguranca"),
            "| supabase-postgres-best-practices |": ("08-infra",),
            "| ads |": ("11-marketing",),
            "| vercel-react-best-practices |": ("05-frontend", "08-infra"),
        }.items():
            for name in files:
                with self.subTest(skill=skill, category=name):
                    text = (ROUTER / "categories" / f"{name}.md").read_text(
                        encoding="utf-8"
                    )
                    self.assertIn(skill, text)

    def test_prompt_hint_points_to_the_category_file(self) -> None:
        hint = build_hint("Corrige o bug no script.")
        self.assertIn("categories/02-software.md", hint)
        self.assertIn("brainstorm-lab antes de superpowers:brainstorming", hint)

    def test_prompt_hint_skips_slash_commands_and_empty_prompts(self) -> None:
        self.assertIsNone(build_hint("/editar-video"))
        self.assertIsNone(build_hint("   "))

    def test_prompt_hint_hook_never_blocks(self) -> None:
        script = FRAMEWORK_ROOT / "scripts" / "agent-framework-prompt-hint"
        for stdin in ("not json", json.dumps({"prompt": "Corrige o bug."})):
            with self.subTest(stdin=stdin):
                result = subprocess.run(
                    [str(script)], input=stdin, capture_output=True, text=True
                )
                self.assertEqual(0, result.returncode)
        self.assertIn("software", result.stdout)

    def test_no_keyword_hit_leaves_the_category_empty(self) -> None:
        decision = route_execution("Ajuste o helper de datas.")
        self.assertEqual("", decision["category"])
        self.assertEqual("", decision["category_file"])


if __name__ == "__main__":
    unittest.main()
