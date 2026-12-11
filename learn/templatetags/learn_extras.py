import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

try:
    import bleach
except ImportError:
    bleach = None

try:
    import markdown as md_lib
except ImportError:
    md_lib = None

register = template.Library()

ALLOWED_MD_TAGS = [
    "p", "br", "strong", "em", "b", "i", "code", "pre",
    "ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6",
    "blockquote", "table", "thead", "tbody", "tr", "th", "td",
    "a", "hr", "span",
]
ALLOWED_MD_ATTRS = {
    "a": ["href", "title", "rel"],
    "code": ["class"],
    "pre": ["class"],
    "span": ["class"],
}


def _render_inline_backticks_safe(text):
    """Escape raw text and cleanly wrap inline `code` and **bold** spans without XSS."""
    escaped = str(escape(text))
    escaped = re.sub(
        r"`([^`\n]+)`",
        r'<code class="cq-inline-code">\1</code>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*\n]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped.replace("\n", "<br>")


@register.filter(name="render_md")
def render_md(text):
    """OWASP-safe Markdown renderer sanitized strictly through bleach.clean()."""
    if not text:
        return ""
    raw = str(text)
    try:
        if md_lib and bleach:
            html = md_lib.markdown(
                raw,
                extensions=["fenced_code", "tables", "nl2br"],
            )
            cleaned = bleach.clean(
                html,
                tags=ALLOWED_MD_TAGS,
                attributes=ALLOWED_MD_ATTRS,
                protocols=["http", "https"],
                strip=True,
            )
            return mark_safe(cleaned)
        rendered = _render_inline_backticks_safe(raw)
        if bleach:
            rendered = bleach.clean(
                rendered,
                tags=ALLOWED_MD_TAGS,
                attributes=ALLOWED_MD_ATTRS,
                protocols=["http", "https"],
                strip=True,
            )
        return mark_safe(rendered)
    except Exception:
        return escape(raw)
