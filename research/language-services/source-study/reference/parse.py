"""Streaming reference extraction from the supported UTF-8 manual format."""
from html.parser import HTMLParser

VOID = set("area base br col embed hr img input link meta param source track wbr".split())
HEADINGS = {"h3", "h4", "h5", "h6"}
SUMMARY = "Recommended Maintenance Schedule"


class _Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.panels = []
        self.capture = None

    def fail(self, reason):
        raise ValueError(f"{reason} on line {self.getpos()[0]}")

    def nearest(self, tag):
        for node in reversed(self.stack):
            if node["tag"] == tag:
                return node
        self.fail("missing " + tag)

    def owner(self):
        for node in reversed(self.stack):
            if node.get("panel") and "title" in node:
                if not node["title"]:
                    self.fail("empty procedure title")
                return node
        self.fail("schedule outside a titled procedure")

    def handle_starttag(self, tag, attrs):
        classes = set((dict(attrs).get("class") or "").split())
        item = {"tag": tag, "line": self.getpos()[0]}
        parent = self.stack[-1] if self.stack else {}
        kind = None
        if tag == "div" and "contentPanel" in classes:
            item.update(panel=True, pairs=[])
            self.panels.append(item)
        if tag == "div" and "panel-heading" in classes and parent.get("panel"):
            item["header_for"] = parent
        if tag in HEADINGS and "header_for" in parent:
            kind = "title"
            item["target"] = parent["header_for"]
        if "maintSchedInterval" in classes or "maintSchedBullet" in classes:
            kind = "interval" if "maintSchedInterval" in classes else "bullet"
            if tag != ("td" if kind == "interval" else "li"):
                self.fail("unexpected schedule field tag")
            row = self.nearest("tr")
            table = self.nearest("table")
            if row.get("table") is not table:
                self.fail("schedule field crosses table boundary")
            owner = self.owner()
            if row.setdefault("owner", owner) is not owner:
                self.fail("schedule row crosses panel boundary")
            item["target"] = row
            if kind == "bullet":
                cell = self.nearest("td")
                if cell.get("row") is not row or "interval" not in row:
                    self.fail("bullet outside the interval row")
        if tag == "tr":
            item["table"] = self.nearest("table")
        if tag == "td":
            item["row"] = self.nearest("tr")
        if kind:
            if self.capture is not None:
                self.fail("overlapping schedule fields")
            item.update(kind=kind, text=[])
            self.capture = item
        if tag not in VOID:
            self.stack.append(item)

    def handle_data(self, data):
        if self.capture is not None:
            self.capture["text"].append(data)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1]["tag"] != tag:
            self.fail("unbalanced " + tag)
        node = self.stack.pop()
        if node is self.capture:
            self.capture = None
            kind = node["kind"]
            target = node["target"]
            value = " ".join("".join(node["text"]).split())
            if not value and kind != "title":
                self.fail("empty " + kind)
            if kind == "bullet":
                target.setdefault("bullets", []).append(value)
            elif kind in target:
                self.fail("repeated " + kind)
            else:
                target[kind] = value
        if tag == "tr" and "owner" in node:
            if not node.get("interval") or not node.get("bullets"):
                self.fail("incomplete schedule row")
            node["owner"]["pairs"].extend(
                (node["interval"], action) for action in node["bullets"]
            )
        if node.get("panel"):
            node["stop"] = self.getpos()[0]

    def finish(self):
        if self.stack:
            self.fail("unclosed tags")
        summaries, details = [], []
        for panel in self.panels:
            if not panel["pairs"]:
                continue
            name = panel["title"]
            if name.startswith(SUMMARY):
                summaries.append(panel["pairs"])
            else:
                details.append((name, panel["line"], panel["stop"], panel["pairs"]))
        if len(summaries) != 1:
            raise ValueError("expected one populated summary panel")
        if not details:
            raise ValueError("no detailed schedule panels")
        return summaries[0], details


def parse(z: bytes) -> tuple[list[tuple[str, str]], list[tuple[str, int, int, list[tuple[str, str]]]]]:
    """Return all summary pairs and titled detail panels in opening-tag order.

    A detail contains the normalized title, inclusive first and last source lines
    of its entire div.contentPanel, and the interval-action pairs it owns.
    """
    reader = _Reader()
    reader.feed(z.decode("utf-8-sig"))
    reader.close()
    return reader.finish()
