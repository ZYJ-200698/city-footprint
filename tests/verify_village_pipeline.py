import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools/village/build_provinces.py"
SPEC = importlib.util.spec_from_file_location("build_provinces", MODULE_PATH)
build_provinces = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_provinces)


class VillagePipelineTest(unittest.TestCase):
    def test_dedupe_only_across_layers(self):
        points = [
            ["1", "同名村", "甲镇", 100.0, 20.0, "原图层"],
            ["1", "同名村", "甲镇", 100.0, 20.0, "原图层"],
            ["1", "同名村", "甲镇", 100.0, 20.0, "修正图层"],
            ["2", "另一村", "乙镇", 101.0, 21.0, "修正图层"],
        ]
        self.assertEqual(len(build_provinces.dedupe_points(points)), 3)

    def test_dedupe_never_uses_pac_alone(self):
        points = [
            ["530000", "甲村", "", 100.0, 20.0, "图层"],
            ["530000", "乙村", "", 101.0, 21.0, "图层"],
        ]
        self.assertEqual(len(build_provinces.dedupe_points(points)), 2)

    def test_hongkong_statistical_unit_fallback(self):
        fields = ["PPU", "SPU", "TPU", "Subunit"]
        rows = [["1", "2", "3", "A012"]]
        self.assertEqual(
            build_provinces.choose_name_field("hongkong", fields, rows),
            ("Subunit", "statistical-unit"),
        )
        self.assertEqual(
            build_provinces.clean_point_name("hongkong", "A012", "statistical-unit"),
            "统计单元 A012",
        )

    def test_guangdong_disputed_land_is_not_a_village(self):
        self.assertEqual(build_provinces.clean_point_name("guangdong", "某村争议地", "suffix"), "")
        self.assertEqual(build_provinces.clean_point_name("guangdong", "正常村", "suffix"), "正常村")


if __name__ == "__main__":
    unittest.main()
