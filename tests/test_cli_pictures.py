"""The CLI only warns about picture links that made it into the output."""

import sys

import pytest

from .conftest import run, sample_book


@pytest.mark.parametrize("fmt", ["rst", "org"])
def test_picture_links(tmp_path, fmt):
    source = sample_book().write(tmp_path / "book.epub")
    out = tmp_path / ("out." + fmt)
    result = run(sys.executable, "-m", "bookport", source, out)
    text = out.read_text(encoding="utf-8")
    assert "images/cover.png" in text and "images/fig.png" in text
    assert not (tmp_path / "images").exists()
    assert len(result.stderr.splitlines()) == 1
    assert b"2 picture links" in result.stderr and b"--pictures" in result.stderr


def test_save_pictures(tmp_path):
    book = sample_book()
    source = book.write(tmp_path / "book.epub")
    out = tmp_path / "converted" / "out.book"
    result = run(sys.executable, "-m", "bookport", source, out, "--to", "rst", "--pictures")
    assert not result.stderr
    for name in ("images/cover.png", "images/fig.png"):
        assert name in out.read_text(encoding="utf-8")
        assert (out.parent / name).read_bytes() == book.resources[name].data


@pytest.mark.parametrize("images,fmt", [(False, "rst"), (True, "man")])
def test_no_picture_links(tmp_path, images, fmt):
    source = sample_book(images=images).write(tmp_path / "book.epub")
    out = tmp_path / ("out." + fmt)
    result = run(sys.executable, "-m", "bookport", source, out)
    assert "images/" not in out.read_text(encoding="utf-8")
    assert not result.stderr
    assert not (tmp_path / "images").exists()
