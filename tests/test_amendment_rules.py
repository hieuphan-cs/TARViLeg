"""Regression cases for Vietnamese amendment instructions."""
import unittest

from pipeline.benchmark.amendment_rules import (  # noqa: E402
    build_title_index,
    chunk_locator,
    embedded_leads,
    instruction_lead,
    is_instruction,
    law_title_key,
    match_chunks,
    parse_instruction,
    parse_refs,
    resolve_law_names,
    resolve_target_docs,
    split_targets_by_act,
    organ_keys,
    amending_organs,
    normalize_ident,
)


def leaves(lead):
    return [(a["amend_type"], r) for a in parse_instruction(instruction_lead(lead)) for r in a["refs"]]


class TestParseRefs(unittest.TestCase):
    def test_lists_and_ranges(self):
        cases = {
            "các Điều 5, 6 và 7": [("5", None, None), ("6", None, None), ("7", None, None)],
            "các điều từ Điều 10 đến Điều 13": [(str(i), None, None) for i in range(10, 14)],
            "khoản 1, khoản 2 và khoản 3 Điều 8": [("8", "1", None), ("8", "2", None), ("8", "3", None)],
            "các khoản 1, 2, 3 Điều 8": [("8", "1", None), ("8", "2", None), ("8", "3", None)],
            "điểm a khoản 2 và khoản 3 Điều 5": [("5", "2", "a"), ("5", "3", None)],
            "điểm a, điểm b khoản 2 Điều 5": [("5", "2", "a"), ("5", "2", "b")],
            "điểm a đến điểm đ khoản 1 Điều 4": [("4", "1", p) for p in ("a", "b", "c", "d", "đ")],
            "khoản 2 Điều 5 và Điều 6": [("5", "2", None), ("6", None, None)],
            "điểm b khoản 3 Điều 3, điểm b khoản 3 Điều 4": [("3", "3", "b"), ("4", "3", "b")],
            "Điều 31a": [("31a", None, None)],
            "khoản 2.6 Điều 2": [("2", "2.6", None)],
            "khoản 4": [(None, "4", None)],
            # "vào" is not "và" + point "o"
            "khoản 5 và khoản 6 vào Điều 24": [("24", "5", None), ("24", "6", None)],
            # A sub-point is narrower than its point: chunk ..._pb_9, not all of point b.
            "tiết b.9 điểm b khoản 2 Điều 2": [("2", "2", "b_9")],
            "tiết a.1, a.3 điểm a khoản 1 Điều 7": [("7", "1", "a_1"), ("7", "1", "a_3")],
        }
        for text, want in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_refs(text), want)

    def test_words_are_not_numbers(self):
        self.assertEqual(parse_refs("điều kiện và khoản này của điều lệ"), [])


class TestParseInstruction(unittest.TestCase):
    def test_article_heading_number_is_not_a_target(self):
        # v1 read "Điều 1." as a target and expired Điều 1 of the base act.
        self.assertEqual(leaves("Điều 1. Sửa đổi, bổ sung một số điều của Nghị định số 103/2024/NĐ-CP"), [])
        self.assertEqual(leaves("Điều 2. Bãi bỏ Điều 7"), [("REPEAL", ("7", None, None))])

    def test_basic_and_passive(self):
        self.assertEqual(leaves("Sửa đổi Khoản 2 Điều 4 như sau:\n\"2. Nội dung mới Điều 9\""), [("MODIFY", ("4", "2", None))])
        self.assertEqual(leaves("Khoản 2 Điều 3 được sửa đổi như sau:"), [("MODIFY", ("3", "2", None))])
        self.assertEqual(leaves("1. Bãi bỏ khoản 18 Điều 16."), [("REPEAL", ("16", "18", None))])
        self.assertEqual(
            leaves("Nghị định này bãi bỏ Khoản 3 Điều 39 Nghị định số 29/2011/NĐ-CP ngày 18 tháng 4 năm 2011"),
            [("REPEAL", ("39", "3", None))],
        )

    def test_two_verbs(self):
        self.assertEqual(
            leaves("Sửa đổi khoản 4 Điều 10 và bãi bỏ khoản 5 Điều 10."),
            [("MODIFY", ("10", "4", None)), ("REPEAL", ("10", "5", None))],
        )
        # The first action has no article: it borrows the next one's.
        self.assertEqual(
            leaves("Sửa đổi khoản 2, bổ sung khoản 3 Điều 5 như sau:"),
            [("MODIFY", ("5", "2", None)), ("ADD", ("5", "3", None))],
        )

    def test_phrase_substitution_does_not_expire(self):
        acts = parse_instruction(instruction_lead(
            "Thay thế cụm từ “Bộ Kế hoạch và Đầu tư” bằng cụm từ “Bộ Tài chính” tại Điều 4, Điều 9 và Điều 21."
        ))
        self.assertEqual({a["amend_type"] for a in acts}, {"PHRASE"})
        self.assertEqual(leaves("Bỏ cụm từ “và cấp huyện” tại khoản 3 Điều 9.")[0][0], "PHRASE")
        self.assertEqual(leaves("Bỏ khoản 3 Điều 9."), [("REPEAL", ("9", "3", None))])

    def test_container_and_add_anchor(self):
        acts = parse_instruction(instruction_lead("Sửa đổi, bổ sung một số khoản của Điều 12 như sau:"))
        self.assertTrue(acts and acts[0]["container"])
        self.assertEqual(leaves("Bổ sung Điều 5a vào sau Điều 5 như sau:"), [("ADD", ("5a", None, None))])
        self.assertEqual(leaves("Bổ sung điểm d vào sau điểm c khoản 2 Điều 7 như sau:"), [("ADD", ("7", "2", "d"))])
        self.assertEqual(leaves("Bổ sung điểm d vào khoản 1 Điều 19 như sau:"), [("ADD", ("19", "1", "d"))])
        self.assertEqual(leaves("Bổ sung Điều 2a sau Điều 2 như sau:"), [("ADD", ("2a", None, None))])

    def test_citations_are_not_targets(self):
        self.assertEqual(
            leaves("Sửa đổi khoản 2 Điều 5 về mức thu quy định tại Điều 7 Nghị định số 1/2020/NĐ-CP như sau:"),
            [("MODIFY", ("5", "2", None))],
        )
        self.assertEqual(
            leaves("Sửa đổi, bổ sung Điều 3 của Thông tư số 10/2020/TT-BTP được sửa đổi, bổ sung năm 2023 như sau:"),
            [("MODIFY", ("3", None, None))],
        )

    def test_partial_content_is_not_the_whole_article(self):
        # 12/2015/NĐ-CP repealed only the business-income rules inside Điều 12-14 of 65/2013/NĐ-CP.
        self.assertEqual(
            leaves("Bãi bỏ các Điều 7, 8 và các quy định về thu nhập từ kinh doanh tại các Điều 12, 13 và 14 tại Nghị định số 65/2013/NĐ-CP."),
            [("REPEAL", ("7", None, None)), ("REPEAL", ("8", None, None))],
        )

    def test_bare_point_takes_clause_of_next_point(self):
        self.assertEqual(
            leaves("Sửa đổi bổ sung điểm c và bổ sung điểm l vào khoản 14 như sau:"),
            [("MODIFY", (None, "14", "c")), ("ADD", (None, "14", "l"))],
        )
        # A clause target does not lend its number to a bare point.
        self.assertEqual(
            leaves("Sửa đổi điểm c, bổ sung khoản 3 Điều 5 như sau:"),
            [("MODIFY", ("5", None, "c")), ("ADD", ("5", "3", None))],
        )

    def test_instruction_after_quoted_content(self):
        text = ("Buộc nộp lại số lợi bất hợp pháp có được do thực hiện hành vi vi phạm.”.\n"
                "29. Sửa đổi, bổ sung Điều 32 như sau:\n“Điều 32. Vi phạm quy định về ...\n1. Bãi bỏ giấy phép ...”")
        self.assertEqual(embedded_leads(text), ["Sửa đổi, bổ sung Điều 32"])
        # Unquoted new content is not read as an instruction.
        self.assertEqual(embedded_leads("Sửa đổi Điều 5 như sau:\n1. Bãi bỏ giấy phép khi ..."), [])
        # Opened with “ in an earlier chunk, closed with a straight quote here.
        self.assertEqual(embedded_leads('quy định tại khoản 6 Điều 7 của Nghị định này.".\n27. Sửa đổi Điều 88 như sau:'), ["Sửa đổi Điều 88"])
        # Straight quotes around a phrase do not end the quoted content.
        self.assertEqual(embedded_leads('“2. Cụm từ "A" và "B" được thay.\nBãi bỏ giấy phép khi ...'), [])

    def test_not_an_instruction(self):
        self.assertFalse(is_instruction(instruction_lead(
            "Khen thưởng theo Nghị định số 65/2014/NĐ-CP thi hành Luật sửa đổi, bổ sung một số điều của Luật thi đua")))
        self.assertEqual(leaves("Danh mục bổ sung phân bón tại Điều 2"), [])


class TestResolution(unittest.TestCase):
    def test_law_name_with_comma(self):
        docs = {
            key: [{"doc_id": did, "doc_identity": ident, "document_title": t, "document_type": "Luật",
                   "issue_date": eff, "effect_date": eff, "expire_date": None}]
            for did, ident, t, eff in [
                ("qlts", "15/2017/QH14", "Luật Quản lý, sử dụng tài sản công số 15/2017/QH14", "2018-01-01"),
                ("ql", "1/2000/QH10", "Luật Quản lý số 1/2000/QH10", "2001-01-01"),
                ("xnk", "107/2016/QH13", "Luật Thuế xuất khẩu, thuế nhập khẩu số 107/2016/QH13", "2016-09-01"),
            ]
            for key in [law_title_key(t)]
        }
        index = build_title_index(docs)
        self_doc = {"doc_id": "self", "doc_identity": "56/2024/QH15", "document_type": "Luật", "effect_date": "2025-01-01"}
        self.assertEqual(
            resolve_law_names("Điều 5. Sửa đổi, bổ sung một số điều của Luật Quản lý, sử dụng tài sản công", self_doc, index),
            ["qlts"],
        )
        self.assertEqual(
            resolve_law_names("Sửa đổi một số điều của Luật Thuế xuất khẩu, thuế nhập khẩu", self_doc, index), ["xnk"]
        )

    def test_history_is_not_a_base_act(self):
        ident_map = {
            "62/2016/nđ-cp": [{"doc_id": "nd62", "doc_identity": "62/2016/NĐ-CP", "document_title": "Nghị định 62/2016/NĐ-CP",
                               "document_type": "Nghị định", "issue_date": "2016-07-01", "effect_date": "2016-07-01"}],
            "35/2023/nđ-cp": [{"doc_id": "nd35", "doc_identity": "35/2023/NĐ-CP", "document_title": "Nghị định 35/2023/NĐ-CP",
                               "document_type": "Nghị định", "issue_date": "2023-06-20", "effect_date": "2023-06-20"}],
        }
        self_doc = {"doc_id": "nd14", "doc_identity": "14/2026/NĐ-CP", "document_type": "Nghị định", "document_title": "", "effect_date": "2026-01-15"}
        h = ("Điều 12. Bãi bỏ một số Điều, Phụ lục ban hành kèm theo Nghị định số 62/2016/NĐ-CP ngày 01 tháng 7 năm 2016 "
             "của Chính phủ (được sửa đổi, bổ sung bởi Nghị định số 35/2023/NĐ-CP ngày 20 tháng 6 năm 2023 của Chính phủ)")
        self.assertEqual(resolve_target_docs(h, self_doc, ident_map, {}), ["nd62"])
        h2 = "Sửa đổi Điều 5 Nghị định số 62/2016/NĐ-CP đã được sửa đổi, bổ sung bởi Nghị định số 35/2023/NĐ-CP"
        self.assertEqual(resolve_target_docs(h2, self_doc, ident_map, {}), ["nd62"])

    def test_chunk_locator(self):
        self.assertEqual(chunk_locator("tt_x_a12b_c1", "tt_x"), ("main", "12b", "1", None))
        self.assertEqual(chunk_locator("qd_x_qdinh_a2_c2.6_pa", "qd_x"), ("attached", "2", "2.6", "a"))
        self.assertEqual(chunk_locator("bl_x_partthu_hai_ch14_a123_c1_pl", "bl_x"), ("main", "123", "1", "l"))
        self.assertEqual(chunk_locator("nd_x_ch6_sec1_a76_c3", "nd_x"), ("main", "76", "3", None))
        self.assertEqual(chunk_locator("tt_x_ch1_a2_c2_pb_9", "tt_x"), ("main", "2", "2", "b_9"))

    def test_match_chunks(self):
        rows = [(cid, *chunk_locator(cid, "d")) for cid in
                ["d_a12", "d_a12a", "d_a12_c2", "d_a12_c2_pa", "d_a12_c2.1", "d_a12_c21", "d_qdinh_a12_c2"]]
        self.assertEqual(sorted(match_chunks(rows, "12", "2", None, False)), ["d_a12_c2", "d_a12_c2.1", "d_a12_c2_pa"])
        self.assertEqual(match_chunks(rows, "12", "2", None, True), ["d_qdinh_a12_c2"])
        self.assertEqual(match_chunks(rows, "12a", None, None, False), ["d_a12a"])
        rows = [(cid, *chunk_locator(cid, "d")) for cid in
                ["d_a2_c2_pb", "d_a2_c2_pb_1", "d_a2_c2_pb_9", "d_a2_c2_pb_90", "d_a10_c4_pc", "d_a10_c14_pc", "d_a11_pc"]]
        self.assertEqual(sorted(match_chunks(rows, "2", "2", "b", False)), ["d_a2_c2_pb", "d_a2_c2_pb_1", "d_a2_c2_pb_9", "d_a2_c2_pb_90"])
        self.assertEqual(match_chunks(rows, "2", "2", "b_9", False), ["d_a2_c2_pb_9"])
        # A point named without its clause is not every clause's point c.
        self.assertEqual(match_chunks(rows, "10", None, "c", False), [])
        self.assertEqual(match_chunks(rows, "11", None, "c", False), ["d_a11_pc"])
        rows = [(cid, *chunk_locator(cid, "d")) for cid in ["d_a15_c2_pd", "d_a15_c2_pdd", "d_a15_c2_pdd_1", "d_a52dd_c1"]]
        self.assertEqual(sorted(match_chunks(rows, "15", "2", "đ", False)), ["d_a15_c2_pdd", "d_a15_c2_pdd_1"])
        self.assertEqual(match_chunks(rows, "52đ", "1", None, False), ["d_a52dd_c1"])
        rows = [(cid, *chunk_locator(cid, "d")) for cid in ["d_a3_c3", "d_a3_c3.3", "d_a3_c3.4", "d_a3_c3.4.1", "d_a6_c2.1"]]
        self.assertEqual(sorted(match_chunks(rows, "3", "3", "4", False)), ["d_a3_c3.4", "d_a3_c3.4.1"])
        self.assertEqual(match_chunks(rows, "6", "2", "2.1", False), ["d_a6_c2.1"])


class TestPartialRepeal(unittest.TestCase):
    def test_partial_content_is_phrase(self):
        from pipeline.benchmark.amendment_rules import parse_instruction
        kinds = lambda l: [a["amend_type"] for a in parse_instruction(l)]
        self.assertEqual(kinds("Bỏ hình phạt tử hình ở các điều 111, 139 và 334."), ["PHRASE"])
        self.assertEqual(kinds("Bãi bỏ nội dung “ghi rõ” tại khoản 1 Điều 3"), ["PHRASE"])
        self.assertEqual(kinds("Bãi bỏ điểm a, điểm b tại khoản 2 Điều 3"), ["REPEAL"])
        self.assertEqual(kinds("Bãi bỏ các điều từ Điều 16 đến Điều 28"), ["REPEAL"])
        self.assertEqual(kinds("Khoản 2 Điều 5 bị bãi bỏ"), ["REPEAL"])
        self.assertEqual(kinds("Bãi bỏ quy định tại khoản 1 Điều 2 Thông tư số 08/2025/TT-NHNN"), ["REPEAL"])
        self.assertEqual(kinds("Bãi bỏ các nội dung được quy định tại khoản 2 Điều 3"), ["REPEAL"])
        self.assertEqual(kinds("Bãi bỏ một phần nội dung quy định tại khoản 2 Điều 3"), ["PHRASE"])
        self.assertEqual(kinds("Bãi bỏ nội dung quy định chế độ báo cáo định kỳ tại khoản 4 Điều 10"), ["PHRASE"])


class TestChapterRepeal(unittest.TestCase):
    def test_parse(self):
        from pipeline.benchmark.amendment_rules import parse_chapter_repeal, chunk_chapter
        self.assertEqual(parse_chapter_repeal("Bãi bỏ Chương II và khoản 1 Điều 44."), ("REPEAL", [(2, None)]))
        self.assertEqual(parse_chapter_repeal("Bãi bỏ Chương I, V của Nội quy cơ sở giam giữ"), ("REPEAL", [(1, None), (5, None)]))
        self.assertEqual(parse_chapter_repeal("Bãi bỏ mục 3 Chương 3 từ Điều 39, 40"), ("REPEAL", [(3, 3)]))
        self.assertEqual(parse_chapter_repeal("Bãi bỏ chương XXVIII;"), ("REPEAL", [(28, None)]))
        self.assertIsNone(parse_chapter_repeal("Bãi bỏ Chương 3 của Phần III Định mức kinh tế - kỹ thuật"))
        self.assertIsNone(parse_chapter_repeal("Bãi bỏ chương trình đào tạo"))
        self.assertIsNone(parse_chapter_repeal("Sửa đổi, bổ sung Chương II"))
        self.assertEqual(chunk_chapter("bl_x_partthu_bay_chxxxvi_sec1_a437_c3", "bl_x"), ("partthu_bay", 36, 1))
        self.assertEqual(chunk_chapter("nd_x_a5_c1", "nd_x"), ("", None, None))
        from pipeline.benchmark.amendment_rules import match_chapter
        rows = [(f"d_{c}", "main") for c in ["ch1_a1", "ch2_sec1_a2", "ch2_sec1_a3", "ch2_sec3_a4", "ch3_a5"]]
        self.assertEqual(match_chapter(rows, "d", 3, None, False), ["d_ch3_a5"])
        self.assertEqual(match_chapter(rows, "d", 2, 3, False), [])  # sec2 is missing: numbering unreliable


class TestCitedActNumbers(unittest.TestCase):
    def test_target_acts_only(self):
        from pipeline.benchmark.amendment_rules import cited_act_numbers
        self.assertEqual(cited_act_numbers("Sửa đổi khoản 39 Điều 2; bãi bỏ khoản 6 Điều 3 của Nghị định số 43/2025/NĐ-CP ngày 28 tháng 02 năm 2025"), ["43/2025/NĐ-CP"])
        self.assertEqual(cited_act_numbers("Sửa đổi điểm a khoản 1 Điều 14 (được sửa đổi, bổ sung tại khoản 3 Điều 106 Nghị định số 77/2025/NĐ-CP)"), [])
        self.assertEqual(cited_act_numbers("Sửa đổi, bổ sung khoản 4 đã được sửa đổi bổ sung bởi khoản 2 Điều 1 Nghị định số 79/2021/NĐ-CP"), [])
        self.assertEqual(cited_act_numbers("Bổ sung điểm c vào khoản 71 để thực thi phương án tại khoản 45 Nghị quyết 60/NQ-CP"), [])
        self.assertEqual(cited_act_numbers("Thay thế từ “A” tại chỉ tiêu [07] mẫu 01-2/GTGT"), [])
        self.assertEqual(cited_act_numbers("Sửa đổi Điều 2: Bảng giá quy định tại Điều 6, Thông tư số 105/2010/TT-BTC"), [])
        self.assertEqual(cited_act_numbers("Bãi bỏ điểm c khoản 1 Điều 15 và nội dung đã sửa đổi liên quan tại Điều 9 Nghị định số 77/2016/NĐ-CP"), [])
        from pipeline.benchmark.amendment_rules import ident_keys
        self.assertTrue(ident_keys("Quyết định 25/QĐ-UBND", cited=True) & ident_keys("25/2024/QĐ-UBND"))
        self.assertTrue(ident_keys("64/2020/QĐ- UBND", cited=True) & ident_keys("64/2020/QĐ-UBND"))
        self.assertFalse(ident_keys("43/2025/NĐ-CP", cited=True) & ident_keys("42/2025/NĐ-CP"))
        self.assertFalse(ident_keys("25/2019/QĐ-UBND", cited=True) & ident_keys("25/2024/QĐ-UBND"))


if __name__ == "__main__":
    unittest.main()


class TestSplitByAct(unittest.TestCase):
    def setUp(self):
        def doc(did, ident, eff):
            return {"doc_id": did, "doc_identity": ident, "document_title": f"Nghị định số {ident}",
                    "document_type": "Nghị định", "effect_date": eff, "expire_date": None, "organs": set()}
        self.index = {}
        for d in (doc("a", "59/2015/NĐ-CP", "2015-08-05"), doc("b", "42/2017/NĐ-CP", "2017-05-20")):
            for key in {d["doc_identity"].lower(), normalize_ident(d["doc_identity"])}:
                self.index.setdefault(key, []).append(d)
        self.me = doc("me", "100/2018/NĐ-CP", "2018-09-15")

    def split(self, text):
        return [(d, refs) for d, refs, _ in split_targets_by_act(text, self.me, self.index, {})]

    def test_each_act_takes_the_provisions_before_it(self):
        self.assertEqual(self.split("Điều 49 Nghị định số 59/2015/NĐ-CP và khoản 15 Điều 1 Nghị định số 42/2017/NĐ-CP"),
                         [("a", [("49", None, None)]), ("b", [("1", "15", None)])])

    def test_history_of_the_first_act_is_not_a_target(self):
        self.assertEqual(self.split("khoản 2 Điều 9 Nghị định số 59/2015/NĐ-CP ngày 5/8/2015 được tại Điều 1 "
                                    "Nghị định số 42/2017/NĐ-CP"), [("a", [("9", "2", None)])])

    def test_unrecognised_citation_does_not_pass_its_provisions_on(self):
        # "QÐ" written with an eth: the provisions belong to 32/2022, never to the act after it.
        self.assertNotIn(("b", [("3", None, None)]), self.split(
            "Điều 3 của Quyết định số 32/2022/QÐ-UBND ngày 4/11/2022. Nghị định số 42/2017/NĐ-CP"))


class TestIssuingBody(unittest.TestCase):
    def test_spelling_and_renamed_city(self):
        self.assertEqual(organ_keys(["UBND Tỉnh Đăk Lăk"]), organ_keys(["HĐND tỉnh Đắk Lắk"]))
        self.assertEqual(organ_keys(["UBND Thành phố Huế"]), organ_keys(["UBND tỉnh Thừa Thiên Huế"]))

    def test_merged_province_from_july_2025(self):
        lao_cai = organ_keys(["UBND tỉnh Lào Cai"])
        yen_bai = organ_keys(["UBND tỉnh Yên Bái"])
        self.assertFalse(amending_organs({"organs": lao_cai, "effect_date": "2025-06-30"}) & yen_bai)
        self.assertTrue(amending_organs({"organs": lao_cai, "effect_date": "2025-07-01"}) & yen_bai)
