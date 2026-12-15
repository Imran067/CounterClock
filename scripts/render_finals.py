"""Print the local slide source using the same Chrome driver as the offline check."""

import base64
import tempfile
from pathlib import Path

from browser_smoke import Page, browser

SOURCE = Path(__file__).resolve().parents[1] / "docs/presentation/CounterCheck-Finals.html"


def render():
    with tempfile.TemporaryDirectory() as tmp, browser({}, Path(tmp)) as ws:
        page = Page(ws, {}, Path(tmp), "file:///")
        page.call("Page.enable")
        page.call("Page.navigate", url=SOURCE.as_uri())
        page.wait(
            "document.readyState==='complete' && document.querySelectorAll('section').length===13 && document.fonts.status==='loaded'"
        )
        problems = page.js("""
        Array.from(document.querySelectorAll('section')).flatMap((s,i)=>{
          const edge = s.getBoundingClientRect();
          const nodes = Array.from(s.children);
          return nodes.filter((e,j)=>{
            const b=e.getBoundingClientRect();
            const next=nodes[j+1]?.getBoundingClientRect();
            return b.right>edge.right || b.bottom>edge.bottom || (next && b.bottom>next.top+1);
          }).map(e=>[i+1,e.tagName,e.textContent.slice(0,30)]);
        })""")
        if problems:
            raise ValueError(problems)
        res = page.call(
            "Page.printToPDF",
            printBackground=True,
            preferCSSPageSize=True,
            displayHeaderFooter=False,
            generateDocumentOutline=True,
            generateTaggedPDF=True,
        )
        SOURCE.with_suffix(".pdf").write_bytes(base64.b64decode(res["data"]))


if __name__ == "__main__":
    render()
