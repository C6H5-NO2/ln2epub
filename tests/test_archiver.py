from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

from ln2epub.libepub.archiver import Archiver


def test_archive_expanded_epub(tmp_path: Path) -> None:
    root = tmp_path / 'book'
    (root / 'EPUB').mkdir(parents=True)
    (root / 'mimetype').write_bytes(b'application/epub+zip')
    (root / 'EPUB' / 'chapter.xhtml').write_bytes(b'<p>Chapter</p>')

    archive = Archiver().run(root_directory=str(root))

    with ZipFile(archive) as epub:
        assert epub.namelist() == ['mimetype', 'EPUB/chapter.xhtml']
        assert epub.getinfo('mimetype').compress_type == ZIP_STORED
        assert epub.read('EPUB/chapter.xhtml') == b'<p>Chapter</p>'
