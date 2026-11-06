import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from repair_benchmark_pool import (check_cache, equivalent, flatten, legal_key,
                                   match_expression, take_distinct)
from extract_admission_regulation import extract


def passage(cid="a", clause="Khoản 1", status="Còn hiệu lực"):
    return {"chunk_id": cid, "doc_identity": "06/2026/TT-BGDĐT",
            "document_title": "Quy chế", "text": "Cùng một nội dung",
            "hierarchy_path": ["Quy chế kèm theo", "Điều 2", clause],
            "node_type": "clause", "issue_date": "2026-02-15",
            "effect_date": "2026-02-15", "expire_date": None,
            "effect_status": status}


class AliasAndRefillTests(unittest.TestCase):
    def test_equal_text_different_location_is_not_an_alias(self):
        self.assertFalse(equivalent(passage(), passage("b", "Khoản 2")))

    def test_issuer_and_regulation_locations_stay_distinct(self):
        b = passage("b")
        b["hierarchy_path"][0] = "Thông tư ban hành"
        self.assertNotEqual(legal_key(passage()), legal_key(b))

    def test_conflicting_metadata_prevents_safe_alias(self):
        self.assertFalse(equivalent(passage(), passage("b", status="Hết hiệu lực một phần")))

    def test_refill_skips_duplicate_body_location_even_if_metadata_differs(self):
        a, duplicate, distinct = passage(), passage("b", status=None), passage("c", "Khoản 2")
        pool, corpus = ["a"], {"a": a}
        added = take_distinct(pool, [(duplicate, {}), (distinct, {})], corpus, 2)
        self.assertEqual(pool, ["a", "c"])
        self.assertEqual([r[0]["chunk_id"] for r in added], ["c"])

    def test_refill_does_not_silently_leave_small_pool(self):
        with self.assertRaisesRegex(ValueError, "Not enough"):
            take_distinct(["a"], [(passage("b"), {})], {"a": passage()}, 2)

    def test_cache_requires_both_fingerprint_and_count(self):
        for meta in ({"fingerprint": "old", "chunk_count": 3},
                     {"fingerprint": "new", "chunk_count": 2}):
            with self.assertRaises(ValueError):
                check_cache(meta, "new", 3)

    def test_fingerprint_uses_original_order_not_sorted_ids(self):
        docs = [{"chunks": [{"chunk_id": "z", "text": "Một"},
                             {"chunk_id": "a", "text": "Hai"}]}]
        rows, digest = flatten(docs)
        self.assertEqual([r["chunk_id"] for r in rows], ["z", "a"])
        reverse = copy.deepcopy(docs)
        reverse[0]["chunks"].reverse()
        self.assertNotEqual(digest, flatten(reverse)[1])

    def test_query_focus_and_fts_input_are_bounded(self):
        expression = match_expression("Lịch sử 1970. Tôi xin hỏi, trọng số là gì?")
        self.assertNotIn("1970", expression)
        self.assertIn('"trọng"', expression)
        self.assertLessEqual(len(match_expression(" ".join("term"+str(i) for i in range(100))).split(" OR ")), 40)


class RegulationExtractionTests(unittest.TestCase):
    def test_last_article_continues_on_page_25_and_excludes_appendix(self):
        pages = ["Số: 06/2026/TT-BGDĐT"] + [""] * 31
        for number in range(1, 22):
            pages[1] += f"Điều {number}. Tiêu đề\n1. Nội dung {number}\n"
        pages[23] = "Điều 22. Xử lý\n1. Đầu\n2. Câu tiếp"
        pages[24] = "tục không được cắt bỏ.\n3. Kết thúc."
        pages[25] = "PHỤ LỤC I\nBảng ngoài phạm vi"
        rows = extract(pages, "hash")
        self.assertEqual(rows[-1]["chunk_id"], "official_06_2026_tt_bgddt_regulation_a22_c3")
        self.assertIn("tục không được cắt bỏ.", rows[-2]["text"])
        self.assertNotIn("Bảng ngoài phạm vi", str(rows))

    def test_missing_article_or_clause_fails_instead_of_partial_export(self):
        pages = ["Số: 06/2026/TT-BGDĐT", "Điều 1. Một\n1. A\n3. C"] + [""] * 30
        with self.assertRaises(ValueError):
            extract(pages, "hash")
        pages[1] += "\n" + "\n".join(f"Điều {n}. Mục\n1. X" for n in range(2, 23))
        with self.assertRaisesRegex(ValueError, "Nonsequential"):
            extract(pages, "hash")


if __name__ == "__main__":
    unittest.main()
