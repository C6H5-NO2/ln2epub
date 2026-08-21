from io import Reader, Writer
from typing import Final, LiteralString

from lxml.builder import ElementMaker as _ElementMaker
from lxml.html import XHTMLParser
from lxml.html import html_to_xhtml as _html_to_xhtml
from lxml.html import xhtml_parser as _lxml_xhtml_parser
from lxml.html import xhtml_to_html as _xhtml_to_html

from .html import HtmlElement, _html_parse
from .xml import XML_NAMESPACE, ElementMaker, QName, _xml_dump

XHTML_NAMESPACE: Final[LiteralString] = 'http://www.w3.org/1999/xhtml'


def xhtml_element_maker(
    *,
    nsmap: dict[str, str] | None = None,
) -> ElementMaker[HtmlElement]:
    # fmt: off
    em = _ElementMaker(
        namespace=XHTML_NAMESPACE,
        nsmap=(nsmap if nsmap else {}) | {
            None: XHTML_NAMESPACE,
            'xml': XML_NAMESPACE,
        },
        makeelement=_lxml_xhtml_parser.makeelement,
    )
    # fmt: on
    return em  # type: ignore


def xhtml_parse(fp: str | Reader[bytes], /) -> HtmlElement:
    return _html_parse(fp, parser=_xhtml_parser)


def xhtml_dump(
    el: HtmlElement,
    fp: str | Writer[bytes],
    /,
    *,
    compact: bool = False,
) -> None:
    if compact:
        iter_children = el.body.iterchildren() if QName(el.tag).localname == 'html' else el.iterchildren()
        for child in iter_children:
            if not child.text and len(child):
                child.text = ''

    _xml_dump(
        el,
        fp,
        method='xml',
        doctype='<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>',
    )


def html_to_xhtml(el: HtmlElement, /) -> None:
    _html_to_xhtml(el)


def xhtml_to_html(el: HtmlElement, /) -> None:
    _xhtml_to_html(el)


def xhtml_document(
    *body_children: HtmlElement,
    lang: str,
    title: str = '',
) -> HtmlElement:
    em = _xhtml_element_maker
    head = em.head(em.title(title))
    body = em.body(*body_children)
    html = em.html(head, body)
    html.set(QName(XML_NAMESPACE, 'lang'), lang)
    return html


_xhtml_element_maker: Final[ElementMaker[HtmlElement]] = xhtml_element_maker()

_xhtml_parser: Final[XHTMLParser] = XHTMLParser(
    encoding='utf-8',
    no_network=True,
    huge_tree=False,
    remove_blank_text=True,
    remove_comments=True,
    remove_pis=True,
)
