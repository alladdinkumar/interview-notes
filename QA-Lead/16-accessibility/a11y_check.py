"""Two accessibility rules built by hand, to understand what a tool such as axe-core does."""
from html.parser import HTMLParser


# @@ contrast
def luminance(color):                                       # "#767676" -> 0.0 black ... 1.0 white
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b             # the eye is most sensitive to green


def contrast(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def readable(text, background, large=False):
    return contrast(text, background) >= (3 if large else 4.5)      # WCAG level AA
# @@ end


# @@ labels
class Checker(HTMLParser):
    """Finds images without alt, and fields without a label."""

    def __init__(self):
        super().__init__()
        self.problems, self.fields, self.labels = [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img" and "alt" not in a:                 # alt="" is fine: decoration
            self.problems.append(f"image without alt: {a.get('src')}")
        if tag == "label" and "for" in a:
            self.labels.add(a["for"])
        if tag in ("input", "select", "textarea") and a.get("type") not in ("hidden", "submit"):
            if not (a.get("aria-label") or a.get("aria-labelledby")):
                self.fields.append(a.get("id"))


def check(html):
    c = Checker()
    c.feed(html)
    return c.problems + [f"field without label: {f}" for f in c.fields if f not in c.labels]
# @@ end


if __name__ == "__main__":
    assert round(contrast("#000000", "#FFFFFF"), 1) == 21 and contrast("#123456", "#123456") == 1
    assert readable("#767676", "#FFFFFF") and not readable("#777777", "#FFFFFF")    # just above, below
    assert readable("#777777", "#FFFFFF", large=True)

    bad = '<img src="logo.png"><input id="mail" placeholder="E-mail"><input type="hidden" id="t">'
    assert check(bad) == ["image without alt: logo.png", "field without label: mail"]
    good = ('<img src="line.png" alt=""><label for="mail">E-mail</label><input id="mail">'
            '<input type="search" aria-label="Search">')
    assert check(good) == []
    print("ok")
