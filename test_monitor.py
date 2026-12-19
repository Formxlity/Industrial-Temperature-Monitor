import io
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

import monitor


def collect(values):
    with redirect_stdout(io.StringIO()):
        return monitor.monitor(values)


class MonitorTests(unittest.TestCase):
    def test_boundaries(self):
        for temp, status in [(69, "正常"), (70, "警告"), (84, "警告"), (85, "危险")]:
            with self.subTest(temp=temp):
                self.assertEqual(monitor.classify(temp), status)

    def test_first_sample_is_not_a_change(self):
        self.assertEqual(monitor.summarize(collect([90]))[1], 0)

    def test_same_status_keeps_every_sample(self):
        rows = collect([72, 80, 80, 84])
        self.assertEqual(len(rows), 4)
        self.assertEqual(monitor.summarize(rows), ({"正常": 0, "警告": 4, "危险": 0}, 0))

    def test_demo(self):
        rows = collect(monitor.DEMO)
        self.assertEqual(monitor.summarize(rows), ({"正常": 3, "警告": 3, "危险": 3}, 6))
        self.assertEqual([r[0] for r in rows if r[4]], [2, 4, 6, 7, 8, 9])

    def test_simulation(self):
        with patch("monitor.time.sleep") as sleep:
            values = list(monitor.simulate())
        self.assertEqual(len(values), 10)
        self.assertTrue(all(30 <= v <= 120 for v in values))
        self.assertEqual(sleep.call_count, 9)
        sleep.assert_called_with(2)

    def test_chart_matches_readme(self):
        rows = collect(monitor.DEMO)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "chart.svg"
            monitor.draw_chart(rows, monitor.summarize(rows)[1], monitor.WARNING, monitor.DANGER, path)
            self.assertEqual(len(ElementTree.parse(path).findall(".//{*}circle")), 9)
            demo = Path(__file__).parent / "docs" / "demo.svg"
            self.assertEqual(path.read_text(encoding="utf-8"), demo.read_text(encoding="utf-8"))

    @unittest.skipUnless(find_spec("openpyxl"), "未安装可选的 Excel 依赖")
    def test_excel_rows(self):
        from openpyxl import load_workbook
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.xlsx"
            monitor.export_excel(collect([70, 84, 85]), path)
            book = load_workbook(path)
            rows = list(book.active.values)
            self.assertEqual(len(rows), 4)
            self.assertEqual([r[2:] for r in rows[1:]], [
                (70, "警告", "否"), (84, "警告", "否"), (85, "危险", "是")
            ])
            book.close()


if __name__ == "__main__":
    unittest.main()
