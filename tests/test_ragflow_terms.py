from unittest import TestCase

from docx_parser.pipeline.processors.ragflow_terms import find_term_aliases


class RagflowTermsTest(TestCase):
    def test_find_term_aliases_matches_canonical_term(self):
        aliases = find_term_aliases("FRP 风管连接前应检查密封垫。")

        self.assertEqual(aliases[0]["term"], "FRP")
        self.assertIn("玻璃钢", aliases[0]["aliases"])
        self.assertEqual(aliases[0]["source"], "whitelist")

    def test_find_term_aliases_matches_alias_text(self):
        aliases = find_term_aliases("垫片材质为 PTFE。")

        self.assertEqual(aliases[0]["term"], "特氟龙")
        self.assertIn("聚四氟乙烯", aliases[0]["aliases"])

    def test_find_term_aliases_ignores_unknown_terms(self):
        aliases = find_term_aliases("普通工具检查。")

        self.assertEqual(aliases, [])
