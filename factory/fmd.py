"""A small markdown renderer for the user's reference pages (standard library only): headings, paragraphs,
bullet and numbered lists, tables, images, links, bold, code, rules, and raw HTML lines (a line that starts
with `<`). Images in a table row sit side by side: that is the visual comparison."""
import html
import re

CSS = ("body{font:15px/1.55 -apple-system,sans-serif;max-width:76rem;margin:2rem auto;padding:0 1.2rem;color:#222}"
       "h1{font-size:1.5rem}h2{margin-top:2.2rem;border-bottom:1px solid #ccc;font-size:1.2rem}h3{font-size:1rem}"
       "code{background:#eee;padding:.1rem .3rem;border-radius:3px}img{max-width:100%;image-rendering:pixelated;"
       "border:1px solid #999}table{border-collapse:collapse;margin:.8rem 0}td,th{border:1px solid #ccc;"
       "padding:.4rem .6rem;vertical-align:top;text-align:left}th{background:#f2f2f2}"
       ".rec{background:#e6f4e6;border-left:4px solid #2e8b2e;padding:.5rem .8rem;margin:.6rem 0}"
       ".ans{background:#fff7d6;border-left:4px solid #e0a800;padding:.5rem .8rem;margin:.6rem 0}")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<a href="\2"><img src="\2" alt="\1" title="\1"></a>', t)
    t = re.sub(r"(?<!\w)\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def render(md, title="reference"):
    out, para, lst = [], [], None
    lines = md.splitlines()

    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            out.append(f"</{lst}>")
            lst = None

    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            flush()
        elif s.startswith("<"):
            flush()
            out.append(ln)
        elif re.match(r"#{1,4} ", s):
            flush()
            n = len(s.split(" ", 1)[0])
            out.append(f"<h{n}>{inline(s[n + 1:])}</h{n}>")
        elif s in ("---", "***"):
            flush()
            out.append("<hr>")
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            head = len(rows) > 1 and all(re.fullmatch(r":?-+:?", c) for c in rows[1])
            out.append("<table>")
            for n, r in enumerate(rows):
                if head and n == 1:
                    continue
                tag = "th" if head and n == 0 else "td"
                out.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in r) + "</tr>")
            out.append("</table>")
            continue
        elif re.match(r"([-*]|\d+\.) ", s):
            kind = "ul" if s[0] in "-*" else "ol"
            if para or lst != kind:
                flush()
                out.append(f"<{kind}>")
                lst = kind
            out.append("<li>" + inline(s.split(" ", 1)[1]) + "</li>")
        elif s.startswith("> "):
            flush()
            out.append(f'<div class="rec">{inline(s[2:])}</div>')
        else:
            if lst:
                flush()
            para.append(s)
        i += 1
    flush()
    return (f"<!doctype html><meta charset=utf-8><title>{html.escape(title)}</title><style>{CSS}</style>\n"
            + "\n".join(out) + "\n")
