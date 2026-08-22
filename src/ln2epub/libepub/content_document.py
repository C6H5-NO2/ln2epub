from typing import Final, LiteralString

from ..libxml import ElementMaker, HtmlElement, xhtml_element_maker

EPUB_NAMESPACE: Final[LiteralString] = 'http://www.idpf.org/2007/ops'


def epub_xhtml_element_maker() -> ElementMaker[HtmlElement]:
    em = xhtml_element_maker(
        nsmap={
            'epub': EPUB_NAMESPACE,
        },
    )
    return em
