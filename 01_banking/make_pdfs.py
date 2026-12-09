import json, textwrap
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from seed import C, DATA, save


def build():
    folder = DATA / "pdfs"
    folder.mkdir(exist_ok=True)
    manifest = []
    for d in json.loads((DATA / "knowledge.json").read_text(encoding="utf8")):
        pdf = Canvas(str(folder / (d["id"] + ".pdf")), pagesize=(600, 800), invariant=1)
        pdf.setTitle(d["title"])
        pdf.setFillColor(HexColor(C["color"]))
        pdf.rect(0, 700, 600, 100, fill=1, stroke=0)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(
            40, 742, C["brand"] + "   /   " + d["id"] + "   /   Training handbook"
        )
        pdf.setFillColorRGB(0.1, 0.18, 0.22)
        pdf.setFont("Helvetica-Bold", 17)
        pdf.drawString(40, 642, d["title"])
        pdf.setFont("Helvetica", 12)
        y = 590
        for p in [
            d["body"],
            "Try this question",
            d["example"],
            "Source module    agents/" + d["kind"] + ".py",
            "Fictional data    /    Edition 1    /    Page 1",
        ]:
            for line in textwrap.wrap(p, 76):
                pdf.drawString(40, y, line)
                y -= 19
            y -= 20
        pdf.save()
        manifest.append({k: d[k] for k in ["id", "title", "kind"]})
    save("manifest.json", manifest)


if __name__ == "__main__":
    build()
