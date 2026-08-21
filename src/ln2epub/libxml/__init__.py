from .html import HtmlElement, html_dump, html_element_maker, html_parse
from .xhtml import XHTML_NAMESPACE, html_to_xhtml, xhtml_document, xhtml_dump, xhtml_element_maker, xhtml_parse, xhtml_to_html
from .xml import XML_NAMESPACE, XMLNS_NAMESPACE, Element, ElementMaker, QName, get_text_tail, set_text_tail, unwrap_sole_child, xml_dump, xml_element_maker

__all__ = (
    'XHTML_NAMESPACE',
    'XMLNS_NAMESPACE',
    'XML_NAMESPACE',
    'Element',
    'ElementMaker',
    'HtmlElement',
    'QName',
    'get_text_tail',
    'html_dump',
    'html_element_maker',
    'html_parse',
    'html_to_xhtml',
    'set_text_tail',
    'unwrap_sole_child',
    'xhtml_document',
    'xhtml_dump',
    'xhtml_element_maker',
    'xhtml_parse',
    'xhtml_to_html',
    'xml_dump',
    'xml_element_maker',
)
