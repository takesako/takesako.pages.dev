"""Render the small Markdown subset used by the bilingual policy documents."""
from html import escape
from pathlib import Path

DIRECTORY = Path(__file__).parent / "source" / "policies"
LABELS = {
    "contact": ("お問い合わせ", "Contact"),
    "privacy": ("プライバシーポリシー", "Privacy Policy"),
    "terms": ("利用規約", "Terms of Use"),
    "legal": ("特定商取引法に基づく表記", "Commercial Disclosure"),
}


def inline(text):
    email = "takesako@prml.in"
    return escape(text).replace(email, f'<a href="mailto:{email}">{email}</a>')


def render(language, slug):
    blocks = (DIRECTORY / f"{slug}.{language}.md").read_text().strip().split("\n\n")
    result = []
    for block in blocks:
        lines = block.splitlines()
        if block.startswith("# "):
            result.append(f"<h1>{inline(block[2:])}</h1>")
        elif block.startswith("## "):
            result.append(f"<h2>{inline(block[3:])}</h2>")
        elif block.startswith("- "):
            result.append("<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>")
        elif block.startswith("|"):
            rows = [[inline(cell.strip()) for cell in line.strip("|").split("|")] for line in lines]
            headers = "".join(f'<th scope="col">{cell}</th>' for cell in rows[0])
            body = "".join(f'<tr><th scope="row">{key}</th><td>{value}</td></tr>' for key, value in rows[2:])
            result.append(f"<table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table>")
        else:
            result.append(f"<p>{inline(block)}</p>")
    return '<article class="policy">' + "".join(result) + "</article>"
