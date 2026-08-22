from ..libxml import ElementMaker, HtmlElement, xhtml_element_maker
from ..util import frozendict, frozenlist
from .segmenter import is_valid_segment_id


class LinenoSegmenter:
    def __init__(self, seg_ranges: frozendict[str, range]):
        # todo: allow list[range]
        self._seg_ranges: frozenlist[tuple[str, range]] = self._validate_seg_ranges(seg_ranges)
        self._em: ElementMaker[HtmlElement] = xhtml_element_maker()

    def segment(self, div: HtmlElement) -> dict[str, HtmlElement]:
        """
        :param div: A normalised <div> with source line number metadata.
        """
        self._assert_lineno(div)

        seg_list_dict: dict[str, list[HtmlElement]] = {}
        el_iter = div.iterchildren()
        el: HtmlElement | None = next(el_iter, None)
        for seg_id, seg_range in self._seg_ranges:
            while el is not None and self._assert_lineno(el) < seg_range.start:
                el = next(el_iter, None)
            seg_children: list[HtmlElement] = []
            while el is not None and self._assert_lineno(el) < seg_range.stop:
                seg_children.append(el)
                el = next(el_iter, None)
            if len(seg_children):
                seg_list_dict[seg_id] = seg_children
            if el is None:
                break

        seg_dict: dict[str, HtmlElement] = {}
        for seg_id, seg_children in seg_list_dict.items():
            section = self._em.section()
            section.extend(seg_children)
            seg_dict[seg_id] = section

        return seg_dict

    def _validate_seg_ranges(self, ranges: frozendict[str, range]) -> list[tuple[str, range]]:
        ranges: list[tuple[str, range]] = list(ranges.items())
        ranges.sort(key=lambda it: it[1].start)
        prev = ('(-inf, 1)', range(1))
        for seg_id, seg_range in ranges:
            if not is_valid_segment_id(seg_id):
                raise ValueError(f'invalid segment identifier `{seg_id}`')
            if not (seg_range.start < seg_range.stop and seg_range.step == 1):
                raise ValueError(f'invalid segment range in `{seg_id}`')
            if seg_range.start < prev[1].stop:
                raise ValueError(f'overlapping segments `{seg_id}` and `{prev[0]}`')
            prev = (seg_id, seg_range)
        return ranges

    @staticmethod
    def _assert_lineno(el: HtmlElement, /) -> int:
        lineno = el.sourceline
        if lineno is None:
            raise ValueError(f'source line unknown for <{el.tag}>')
        return lineno
