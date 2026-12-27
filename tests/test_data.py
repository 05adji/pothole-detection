import zipfile

import pytest

from src.convert import to_yolo, voc_boxes
from src.download import safe_extract, wanted_member


def test_to_yolo_normalizes():
    assert to_yolo((10, 20, 30, 60), 100, 100) == pytest.approx((0.2, 0.4, 0.2, 0.4))


def test_to_yolo_clips_to_image():
    assert to_yolo((-10, 0, 50, 200), 100, 100) == pytest.approx((0.25, 0.5, 0.5, 1.0))


def test_to_yolo_rejects_empty_box():
    assert to_yolo((120, 10, 150, 20), 100, 100) is None


def test_voc_boxes_keeps_only_pothole(tmp_path):
    obj = ("<object><name>{}</name><bndbox><xmin>1</xmin><ymin>2</ymin>"
           "<xmax>3</xmax><ymax>4</ymax></bndbox></object>")
    xml = tmp_path / "a.xml"
    xml.write_text(f"<annotation>{obj.format('D00')}{obj.format('D40')}</annotation>")
    assert voc_boxes(xml, "D40") == [(1.0, 2.0, 3.0, 4.0)]


def test_only_train_files_are_wanted():
    assert wanted_member("Japan/train/images/a.jpg")
    assert not wanted_member("Japan/test/images/a.jpg")


def test_safe_extract_blocks_path_traversal(tmp_path):
    path = tmp_path / "bad.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("../evil.txt", "x")
    with zipfile.ZipFile(path) as z, pytest.raises(ValueError):
        safe_extract(z, "../evil.txt", tmp_path / "out")
