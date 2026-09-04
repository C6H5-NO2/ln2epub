import pytest

from ln2epub.util.path import is_valid_filename


@pytest.mark.parametrize(
    ('filename', 'expected'),
    [
        ('file', True),
        ('', False),
        ('f' * 128, False),
        ('file.', False),
        ('file.ext', True),
        ('../file', False),
        ('file..ext', False),
        ('COM0', False),
        ('COM0.0', False),
        ('COM00', True),
        ('0COM0', True),
        ('a-zA-Z0-9_', True),
        ('a-z A-Z', False),
        ('中文', False),
    ],
)
def test_is_valid_filename(filename: str, expected: bool) -> None:
    assert is_valid_filename(filename) is expected
