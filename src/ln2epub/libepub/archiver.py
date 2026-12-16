import logging
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from pathlib import Path
from shutil import copyfileobj, rmtree
from typing import Final, LiteralString
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

_LOGGER: Final[logging.Logger] = logging.getLogger(__name__)

_MIMETYPE: Final[LiteralString] = 'mimetype'

_IGNORED_DIR: Final[AbstractSet[str]] = {
    '.git',
    '.svn',
}

_IGNORED_FILE: Final[AbstractSet[str]] = {
    '.DS_Store',
    '._DS_Store',
    'Thumbs.db',
    'ehthumbs.db',
    'desktop.ini',
}


def __raise_error(e: OSError, /) -> None:
    raise e


# todo: make util
def _shallow_unlink(p: str | Path, /) -> None:
    p: Path = Path(p)
    if p.is_mount():
        raise OSError()
    elif p.is_symlink():
        p.unlink(missing_ok=True)
    elif p.is_junction():
        p.rmdir()
    elif p.is_dir(follow_symlinks=False):
        rmtree(p)
    else:
        p.unlink(missing_ok=True)


@dataclass(eq=False, order=False, frozen=True, match_args=False, kw_only=True)
class Archiver:
    overwrite: bool = False

    def run(
        self,
        *,
        root_directory: str,
    ) -> str:
        # See https://raw.githubusercontent.com/w3c/epubcheck/refs/heads/main/src/main/java/com/adobe/epubcheck/util/Archive.java

        root_directory: Path = Path(root_directory)
        if not root_directory.is_dir(follow_symlinks=False):
            raise NotADirectoryError(root_directory)
        root_directory: Path = root_directory.resolve(strict=True)

        output_path = root_directory.with_name(root_directory.name + '.epub')
        if self.overwrite:
            _shallow_unlink(output_path)
        if output_path.exists(follow_symlinks=False):
            raise FileExistsError(output_path)

        paths: list[str] = []
        for root, dirs, files in root_directory.walk(on_error=__raise_error):
            dirs[:] = [d for d in dirs if d not in _IGNORED_DIR]
            for file in files:
                if file in _IGNORED_FILE:
                    continue
                path = Path(root).joinpath(file)
                if not path.is_file(follow_symlinks=False):
                    continue
                path = path.resolve(strict=True).relative_to(root_directory).as_posix()
                paths.append(path)
        paths.sort(key=lambda p: p.encode('utf-8'))
        if _MIMETYPE in paths:
            paths.remove(_MIMETYPE)
            paths.insert(0, _MIMETYPE)
        _LOGGER.debug('collected %s', paths)

        with ZipFile(output_path, 'w') as dst:
            for path in paths:
                src = root_directory.joinpath(path)
                info = ZipInfo(filename=path, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_STORED if path == _MIMETYPE else ZIP_DEFLATED
                info.create_system = 3  # Unix
                info.flag_bits |= 1 << 11  # UTF8
                info.external_attr = 0o100644 << 16  # -rw-r--r--
                info.file_size = src.stat().st_size
                with src.open('rb') as fsrc, dst.open(info, 'w') as fdst:
                    copyfileobj(fsrc, fdst)

        return output_path.resolve(strict=True).as_posix()


if __name__ == '__main__':
    import sys

    logging.basicConfig(level=logging.DEBUG)
    Archiver().run(root_directory=sys.argv[1])
