"""End-to-end tests using the actual compressed, flattened Colab format."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path

from pipeline.benchmark.build_amendment_map import build_amendment_map

BASE = "Nghị định số 10/2020/NĐ-CP"
AMEND = f"Sửa đổi, bổ sung một số điều của {BASE}"


class TestBundleGraph(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.docs, self.rows, self.organs = [], [], {}

    def act(self, did, number, title, date, chunks, exp=None, dtype="Nghị định", organ=None):
        idx = len(self.docs)
        self.docs.append([did, number, title, dtype, date, exp, 0, 1])
        if organ:
            self.organs[did] = [organ]
        for loc, text in chunks.items():
            # Deliberately wrong old chunk expiry. It must never influence the graph.
            self.rows.append([f"{did}_{loc}", idx, date, "2020-01-02", text])

    def build(self):
        with gzip.open(self.folder / "docs_meta.json.gz", "wt") as f:
            json.dump(self.docs, f)
        with gzip.open(self.folder / "chunks_3M.jsonl.gz", "wt") as f:
            for row in self.rows:
                f.write(json.dumps(row) + "\n")
        if self.organs:
            with gzip.open(self.folder / "doc_organs.json.gz", "wt") as f:
                json.dump(self.organs, f)
        return build_amendment_map(self.folder, self.folder / "graph.json")

    def base(self, exp=None):
        self.act("nd_base", "10/2020/NĐ-CP", BASE, "2020-01-01", {
            "a1": "Điều 1 Điều 1. Phạm vi",
            "a2": "Điều 2 Điều 2. Nguyên tắc",
            "a3_c1": "Điều 3 khoản 1 Điều 3. Phí Khoản 1 Mức phí",
            "a3_c2": "Điều 3 khoản 2 Điều 3. Phí Khoản 2 Lệ phí",
            "a3_c3_pdd": "Điều 3 khoản 3 điểm dd Điều 3. Phí Khoản 3 Điểm đ Khác",
            "a3a": "Điều 3 Điều 3a. Biểu phí",
        }, exp)

    def amend(self, chunks):
        self.act("nd_amend", "15/2021/NĐ-CP", AMEND, "2021-04-01", chunks)

    def test_flattened_heading_and_repeated_body(self):
        self.base()
        cmd = "Sửa đổi khoản 2 Điều 3 như sau"
        self.amend({
            "a1_c1": f"Điều 1 khoản 1 Điều 1. {AMEND} Khoản 1. {cmd} {cmd}:\n“2. Mức mới.”",
            "a1_c2": f"Điều 1 khoản 2 Điều 1. {AMEND} Khoản 2 Thay thế cụm từ “Mức” tại Điều 2.",
            "a1_c3": f"Điều 1 khoản 3 Điều 1. {AMEND} Khoản 3 Bãi bỏ điểm đ khoản 3 Điều 3.",
        })
        graph = self.build()
        ov = graph["provision_overrides"]
        self.assertEqual(set(ov), {"nd_base_a3_c2", "nd_base_a3_c3_pdd"})
        self.assertEqual(ov["nd_base_a3_c2"]["expire_date"], "2021-04-01")
        self.assertEqual(ov["nd_base_a3_c3_pdd"]["amend_status"], "REPEAL")
        self.assertEqual(len(graph["article_amendment_chains"]["nd_base:3"]), 1)

    def test_container_versus_replacement_split_over_children(self):
        self.base()
        self.amend({
            "a1_c1_pa": f"Điều 1 khoản 1 điểm a Điều 1. {AMEND} Khoản 1. Sửa đổi Điều 3 như sau Điểm a Sửa đổi khoản 1 như sau:\n“1. Mới.”",
            "a1_c2_pa": f"Điều 1 khoản 2 điểm a Điều 1. {AMEND} Khoản 2. Sửa đổi Điều 2 như sau Điểm a Dữ liệu mới",
            "a1_c2_pb": f"Điều 1 khoản 2 điểm b Điều 1. {AMEND} Khoản 2. Sửa đổi Điều 2 như sau Điểm b Miễn phí",
        })
        ov = self.build()["provision_overrides"]
        self.assertEqual(set(ov), {"nd_base_a3_c1", "nd_base_a2"})
        self.assertEqual(ov["nd_base_a2"]["amended_by"][0]["chunk_id"], "nd_amend_a1_c2_pa")

    def test_addition_and_partial_change_do_not_expire_anchors(self):
        self.base()
        self.amend({
            "a1": "Điều 1 Điều 1. Bổ sung Điều 2a vào sau Điều 2.",
            "a2": "Điều 2 Điều 2. Sửa đổi nội dung gạch đầu dòng thứ nhất thuộc điểm đ khoản 3 Điều 3.",
        })
        data = self.build()
        self.assertFalse(data["provision_overrides"])
        self.assertIn("nd_base:2a", data["article_amendment_chains"])

    def test_half_open_interval_and_unresolved_explicit_act(self):
        self.base("2021-04-01")
        self.amend({"a1": "Điều 1 Điều 1. Bãi bỏ Điều 2."})
        self.act("nd_other", "16/2020/NĐ-CP", AMEND, "2020-07-01", {
            "a1": "Điều 1 Điều 1. Sửa đổi khoản 1 Điều 3 của Nghị định số 88/2019/NĐ-CP.",
        })
        self.assertFalse(self.build()["provision_overrides"])

    def test_separate_omnibus_targets(self):
        self.base()
        second = "Nghị định số 11/2020/NĐ-CP"
        self.act("nd_b", "11/2020/NĐ-CP", second, "2020-02-01", {"a2": "Điều 2"})
        self.act("nd_both", "16/2021/NĐ-CP", AMEND + " và " + second, "2021-05-01", {
            "a1_c1": f"Điều 1 khoản 1 Điều 1. {AMEND} Khoản 1 Bãi bỏ Điều 2.",
            "a2_c1": "Điều 2 khoản 1 Điều 2. Sửa đổi một số điều Khoản 1 Bãi bỏ Điều 1.",
        })
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a2"})

    def test_source_with_two_targets_stays_until_both_are_superseded(self):
        self.base()
        self.amend({"a1": "Điều 1 Điều 1. Sửa đổi Điều 1 và Điều 2 như sau:"})
        self.act("nd_next", "11/2022/NĐ-CP", AMEND, "2022-03-01",
                 {"a1": "Điều 1 Điều 1. Bãi bỏ Điều 1."})
        self.assertNotIn("nd_amend_a1", self.build()["provision_overrides"])
        self.act("nd_last", "12/2023/NĐ-CP", AMEND, "2023-03-01",
                 {"a1": "Điều 1 Điều 1. Bãi bỏ Điều 2."})
        graph = self.build()
        self.assertEqual(graph["provision_overrides"]["nd_amend_a1"]["expire_date"], "2023-03-01")

    def test_mismatched_metadata_cannot_overwrite_graph(self):
        self.base()
        self.rows[0][1] = -1
        path = self.folder / "graph.json"
        path.write_text("original")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(path.read_text(), "original")

    def test_same_number_different_provinces(self):
        for did, province in (("qd_binh", "Quảng Bình"), ("qd_thuan", "Bình Thuận")):
            self.act(did, "36/2016/QĐ-UBND", f"Quy định cấp phép xây dựng tại tỉnh {province}",
                     "2016-10-01", {"a2": "Điều 2"}, dtype="Quyết định")
        self.act("qd_sua", "40/2017/QĐ-UBND",
                 "Sửa đổi quy định cấp phép xây dựng tại tỉnh Quảng Bình ban hành kèm theo Quyết định số 36/2016/QĐ-UBND",
                 "2017-10-01", {"a1": "Điều 1 Điều 1. Sửa đổi Điều 2 như sau:"}, dtype="Quyết định")
        self.assertEqual(set(self.build()["provision_overrides"]), {"qd_binh_a2"})

    def test_ambiguous_local_number_is_skipped(self):
        for did, date in (("qd_a", "2016-10-01"), ("qd_b", "2016-12-01")):
            self.act(did, "36/2016/QĐ-UBND", "Quy định mức thu", date, {"a2": "Điều 2"}, dtype="Quyết định")
        self.act("qd_sua", "40/2017/QĐ-UBND", "Sửa đổi Quyết định số 36/2016/QĐ-UBND",
                 "2017-10-01", {"a1": "Điều 1 Điều 1. Bãi bỏ Điều 2."}, dtype="Quyết định")
        self.assertFalse(self.build()["provision_overrides"])

    def test_long_repeal_has_its_own_target_at_the_end(self):
        self.base()
        refs = "; ".join(f"khoản {i} Điều 45" for i in range(1, 35))
        self.act("nd_misc", "09/2021/NĐ-CP", "Nghị định thi hành", "2021-03-01", {
            "a4_c1": f"Điều 4 khoản 1 Điều 4. Hiệu lực Khoản 1 Bãi bỏ {refs}; Điều 2 của {BASE}.",
        })
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a2"})

    def test_chapter_supplies_target_above_container_article(self):
        self.base()
        self.act("nd_omni", "15/2021/NĐ-CP", "Sửa đổi các Nghị định trong lĩnh vực lâm nghiệp", "2021-02-01", {
            "ch4_a67_c2": ("Điều 67 khoản 2 Chương IV. SỬA ĐỔI, BỔ SUNG MỘT SỐ ĐIỀU CỦA NGHỊ ĐỊNH SỐ "
                           "10/2020/NĐ-CP ĐƯỢC SỬA ĐỔI TẠI NGHỊ ĐỊNH SỐ 01/2021/NĐ-CP "
                           "Điều 67. Sửa đổi, bổ sung một số điểm, khoản của Điều 3 "
                           "Khoản 2. Sửa đổi điểm đ khoản 3 như sau Sửa đổi điểm đ khoản 3 như sau:")
        })
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a3_c3_pdd"})

    def test_audit_flags_at_boundary_without_rewriting_labels(self):
        from pipeline.benchmark.audit_amendment_map import audit

        self.base()
        self.amend({"a1": "Điều 1 Điều 1. Sửa đổi Điều 2 như sau:"})
        self.build()
        queries = self.folder / "TARViLeg_benchmark.json"
        labels = json.dumps([
            {"id": "q1", "target_time": "2021-03-31", "true": ["nd_base_a2"]},
            {"id": "q2", "target_time": "2021-04-01", "true": ["nd_base_a2"]},
        ])
        queries.write_text(labels)
        report = audit(self.folder, self.folder / "graph.json")
        self.assertEqual(report["summary"]["queries_with_all_pairs_flagged"], ["q2"])
        self.assertEqual(queries.read_text(), labels)
        graph_path = self.folder / "graph.json"
        graph = json.loads(graph_path.read_text())
        graph["provision_overrides"]["nd_base_a2"]["amended_by"][0]["chunk_id"] = "missing"
        graph_path.write_text(json.dumps(graph))
        with self.assertRaisesRegex(ValueError, "Missing source"):
            audit(self.folder, graph_path)

    def test_local_date_from_own_instrument_only(self):
        self.base()
        self.amend({
            "a1_c1": "Điều 1 khoản 1 Điều 1. Nội dung Khoản 1 Bãi bỏ Điều 2.",
            "a1_c2": "Điều 1 khoản 2 Điều 1. Nội dung Khoản 2 Bãi bỏ Điều 1.",
            "a2": ("Điều 2 Điều 2. Khoản 1 Điều 1 Nghị định này có hiệu lực từ ngày 01 tháng 06 năm 2021. "
                   "Khoản 2 Điều 1 Nghị định số 11/2020/NĐ-CP có hiệu lực từ ngày 01/08/2021."),
        })
        graph = self.build()
        self.assertEqual(graph["individual_starts"], {
            "nd_amend_a1_c1": {"effect_date": "2021-06-01", "evidence": "nd_amend_a2"}
        })
        self.assertEqual(graph["provision_overrides"]["nd_base_a2"]["expire_date"], "2021-06-01")
        self.assertEqual(graph["provision_overrides"]["nd_base_a1"]["expire_date"], "2021-04-01")

    def test_annex_phrase_and_correction_are_auditable(self):
        self.base()
        self.amend({
            "a1": "Điều 1 Điều 1. Thay thế Phụ lục I tại khoản 2 Điều 3.",
            "a2": "Điều 2 Điều 2. Thay thế cụm từ “Phí” tại khoản 2 Điều 3.",
            "a3": "Điều 3 Điều 3. Đính chính khoản 2 Điều 3.",
        })
        graph = self.build()
        self.assertFalse(graph["provision_overrides"])
        self.assertEqual({n["amend_type"] for n in graph["non_expiring_annotations"]},
                         {"ANNEX", "PHRASE", "CORRECT"})

    def test_implementation_condition_is_not_a_command(self):
        self.base()
        self.amend({
            "a1": "Điều 1 Điều 1. Sửa đổi khoản 1 Điều 3 như sau:\n“1. Mức thu mới.”",
            "a3_c2": ("Điều 3 khoản 2 Điều 3. Điều khoản thi hành Khoản 2 Khi các văn bản quy định "
                      "tại Nghị định này được sửa đổi, bổ sung hoặc thay thế thì áp dụng văn bản mới."),
        })
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a3_c1"})

    def test_whole_article_supersedes_previous_clause(self):
        self.base()
        self.amend({"a1": "Điều 1 Điều 1. Sửa đổi khoản 2 Điều 3 như sau:\n“2. Mức mới.”"})
        self.act("nd_next", "16/2022/NĐ-CP", AMEND, "2022-06-01",
                 {"a1": "Điều 1 Điều 1. Bãi bỏ Điều 3."})
        graph = self.build()
        self.assertEqual(graph["provision_overrides"]["nd_amend_a1"]["expire_date"], "2022-06-01")

    def test_inline_note_requires_exact_source_and_own_scope(self):
        self.act("nd_base", "10/2020/NĐ-CP", BASE, "2020-01-01", {
            "a3_c1": ("Điều 3 khoản 1 Điều 3. Phí Khoản 1 Phí mới.\n"
                      "(Khoản này được sửa đổi bởi khoản 1 Điều 2 Nghị định số 15/2021/NĐ-CP.)"),
            "a3_c2": ("Điều 3 khoản 2 Điều 3. Phí Khoản 2 Theo Điều 4 của Nghị định khác "
                      "(được sửa đổi bởi khoản 1 Điều 2 Nghị định số 15/2021/NĐ-CP.)"),
        })
        self.amend({"a2_c1": "Điều 2 khoản 1 Điều 2. Phí Khoản 1 Mức thu mới."})
        overrides = self.build()["provision_overrides"]
        self.assertEqual(set(overrides), {"nd_base_a3_c1"})
        self.assertEqual(overrides["nd_base_a3_c1"]["amended_by"][0]["chunk_id"], "nd_amend_a2_c1")

    def test_passive_heading_only_frames_the_next_instruction(self):
        self.base()
        self.amend({
            "a1_c1": "Điều 1 khoản 1 Điều 1. Nội dung Khoản 1 Phần trước.”\n2. Điều 3 được sửa đổi, bổ sung như sau:",
            "a1_c2": "Điều 1 khoản 2 Điều 1. Nội dung Khoản 2 Sửa đổi khoản 1 Điều 3 như sau:\n“1. Mức mới.”",
        })
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a3_c1"})

    def test_issuing_body_separates_identical_titles(self):
        # Two provinces issued "36/2016/QĐ-UBND" under the same title; only the issuing body differs.
        for did, organ in (("qd_a", "UBND tỉnh Quảng Bình"), ("qd_b", "UBND tỉnh Bình Thuận")):
            self.act(did, "36/2016/QĐ-UBND", "Quy định mức thu", "2016-10-01", {"a2": "Điều 2"},
                     dtype="Quyết định", organ=organ)
        self.act("qd_sua", "40/2017/QĐ-UBND", "Sửa đổi Quyết định số 36/2016/QĐ-UBND", "2017-10-01",
                 {"a1": "Điều 1 Điều 1. Bãi bỏ Điều 2."}, dtype="Quyết định", organ="HĐND tỉnh Bình Thuận")
        self.assertEqual(set(self.build()["provision_overrides"]), {"qd_b_a2"})

    def test_merged_province_amends_acts_of_the_absorbed_one(self):
        for did, organ in (("qd_lc", "UBND tỉnh Lào Cai"), ("qd_yb", "UBND tỉnh Yên Bái")):
            self.act(did, "15/2024/QĐ-UBND", "Quy định giá dịch vụ", "2024-04-01", {"a2": "Điều 2"},
                     dtype="Quyết định", organ=organ)
        line = "Bãi bỏ Điều 2 Quyết định số 15/2024/QĐ-UBND ngày 20/3/2024 của UBND tỉnh Yên Bái."
        self.act("qd_old", "30/2024/QĐ-UBND", "Bãi bỏ một số quyết định", "2024-10-01",
                 {"a1": f"Điều 1 Điều 1. {line}"}, dtype="Quyết định", organ="UBND tỉnh Lào Cai")
        self.assertFalse(self.build()["provision_overrides"])  # before 1 July 2025: another province
        self.act("qd_new", "22/2025/QĐ-UBND", "Bãi bỏ một số quyết định", "2025-09-19",
                 {"a1": f"Điều 1 Điều 1. {line}"}, dtype="Quyết định", organ="UBND tỉnh Lào Cai")
        self.assertEqual(set(self.build()["provision_overrides"]), {"qd_yb_a2"})

    def test_undated_copy_does_not_hide_the_base_act(self):
        self.base()
        self.act("nd_copy", "10/2020/NĐ-CP", BASE, None, {"a2": "Điều 2"})
        self.amend({"a1": "Điều 1 Điều 1. Bãi bỏ Điều 2."})
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a2"})

    def test_duplicate_copy_of_the_base_act(self):
        self.base()
        self.act("nd_twin", "10/2020/NĐ-CP", BASE, "2020-01-01", {"a2": "Điều 2"})
        self.amend({"a1": "Điều 1 Điều 1. Bãi bỏ Điều 2."})
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a2", "nd_twin_a2"})

    def test_two_acts_in_one_instruction(self):
        self.base()
        self.act("nd_b", "11/2020/NĐ-CP", "Nghị định số 11/2020/NĐ-CP", "2020-02-01",
                 {"a2": "Điều 2", "a3_c1": "Điều 3 khoản 1 Điều 3. Phí Khoản 1 Mức phí"})
        self.amend({"a5_c2": ("Điều 5 khoản 2 Điều 5. Hiệu lực thi hành Khoản 2 Thay thế Điều 2 Nghị định số "
                              "10/2020/NĐ-CP và khoản 1 Điều 3 Nghị định số 11/2020/NĐ-CP.")})
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a2", "nd_b_a3_c1"})

    def test_clause_about_cited_acts_is_not_a_command(self):
        self.base()
        self.amend({
            "a1": "Điều 1 Điều 1. Sửa đổi khoản 1 Điều 3 như sau:\n“1. Mức thu mới.”",
            "a4_c2": ("Điều 4 khoản 2 Điều 4. Điều khoản thi hành Khoản 2 Trong quá trình thực hiện, các văn bản "
                      "dẫn chiếu tại Nghị định này được sửa đổi, bổ sung hoặc thay thế bằng văn bản mới thì áp "
                      "dụng theo văn bản mới."),
        })
        self.assertEqual(set(self.build()["provision_overrides"]), {"nd_base_a3_c1"})

    def test_review_strata_are_disjoint_and_reproducible(self):
        from pipeline.benchmark.audit_amendment_map import review_sample

        first = {"expire_date": "2021-01-01", "amended_by": []}
        second = {"expire_date": "2022-01-01", "amended_by": []}
        old = {"a": first, "b": first, "c": first}
        new = {"a": first, "b": second, "d": second}
        items = review_sample(old, new)
        self.assertEqual(items, review_sample(old, new))
        self.assertEqual(len(items), 4)
        self.assertEqual({i["chunk_id"]: i["stratum"] for i in items}, {
            "a": "same_date", "b": "changed_date", "c": "only_previous", "d": "only_current",
        })
