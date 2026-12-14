"""Search database operations."""
import re
from sqlalchemy import and_
from utils.search_utils import query_variants


def _query_forms(query: str) -> list[str]:
    """query_variants без раскладочного мусора: формы со знаками между букв («g;.s», «v]k.»)
    получаются, только когда запрос и так набран правильно."""
    variants = query_variants(query)
    return [v for i, v in enumerate(variants) if re.search(r"\w", v) and (i == 0 or not re.search(r"\w[^\w\s'-]+\w", v))]


def _word_starts(col, form: str):
    """Каждое слово формы — начало какого-то слова в col (\\m). Не подстрокой: транслит-обрезки
    вроде «olt» иначе находят «Travolta». GIN trgm-индекс умеет и регэкспы."""
    return and_(*[col.op("~*")(r"\m" + re.escape(w)) for w in re.findall(r"\w+", form)])
