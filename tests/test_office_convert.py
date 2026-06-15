from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from docx_parser.pipeline.converters.office_convert import normalize_input


def write_minimal_docx(path: Path) -> None:
    with ZipFile(path, "w", ZIP_DEFLATED) as docx:
        docx.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml"
    ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>""",
        )
        docx.writestr(
            "word/document.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body><w:p><w:r><w:t>sample</w:t></w:r></w:p></w:body>
</w:document>""",
        )


class OfficeConvertTest(TestCase):
    def test_normalize_docx_skips_libreoffice_when_pdf_is_disabled(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            write_minimal_docx(source)

            with patch(
                "docx_parser.pipeline.converters.office_convert.convert_with_libreoffice"
            ) as convert_mock:
                normalized = normalize_input(source, root / "intermediate", create_pdf=False)

            self.assertTrue(normalized.docx_path.exists())
            self.assertIsNone(normalized.pdf_path)
            convert_mock.assert_not_called()

    def test_normalize_docx_continues_when_pdf_conversion_fails(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            write_minimal_docx(source)

            with patch(
                "docx_parser.pipeline.converters.office_convert.convert_with_libreoffice",
                side_effect=RuntimeError("pdf failed"),
            ):
                normalized = normalize_input(source, root / "intermediate")

            self.assertTrue(normalized.docx_path.exists())
            self.assertIsNone(normalized.pdf_path)
            self.assertIn(
                "pdf failed",
                (root / "intermediate" / "normalization-warning.txt").read_text(encoding="utf-8"),
            )

    def test_normalize_docx_rejects_non_docx_container(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "bad.docx"
            source.write_bytes(b"not a zip based docx")

            with self.assertRaisesRegex(ValueError, "不是有效的 .docx"):
                normalize_input(source, root / "intermediate")
