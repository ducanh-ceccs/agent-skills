"""decks.py: a picture in its placeholder, the years under a chart and a number in a box with an equation change, and it answers: the same words, numbers and notes."""
from _take import *  # noqa: F403

MAKE = """
import sys, json
from pptx import Presentation
from pptx.util import Inches
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from PIL import Image
from lxml import etree
o = json.loads(sys.argv[2])
Image.new("RGB", (60, 40), o.get("colour", "red")).save("p.png")
p = Presentation()
def slide(title, text=None, layout=5):
    s = p.slides.add_slide(p.slide_layouts[layout])
    s.shapes.title.text = title
    if text:
        b = s.shapes.add_textbox(Inches(1), Inches(2), Inches(6), Inches(1))
        b.text_frame.text = text
        return s, b
    return s, None
slide("Benches bring riders", f"Riders up {o.get('share', 45)} % at stops with a bench")
s, _ = slide("The bench at the park", layout=8)
s.placeholders[1].insert_picture("p.png")
s, _ = slide("Riders by year")
c = CategoryChartData()
c.categories = [o.get("year", "2020"), "2021"]
c.add_series("riders", (3, 4))
s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(2), Inches(5), Inches(3), c)
s, b = slide("How we count", f"The rate is {o.get('rate', 7)} riders for each bench")
if o.get("boxed", True):                    # as PowerPoint writes a text box that holds an equation
    M = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
    a = etree.SubElement(b._element.getparent(), M + "AlternateContent")
    c = etree.SubElement(a, M + "Choice")
    c.set("Requires", "a14")
    c.append(b._element)
slide("To remember", "Benches gave 45 % more riders")
p.save(sys.argv[1])
"""
import json
d = folder()
def compare(**new):
    for name, o in (("before.pptx", {}), ("after.pptx", new)):
        code, out, err = run([PY, "-c", MAKE, name, json.dumps(o)], d)
        assert code == 0, err
    code, out, err = run([PY, str(SKILLS / "research-slides/scripts/decks.py"), "before.pptx", "after.pptx"], d)
    return out + err

bad = [name for name, new in (("picture", dict(colour="blue")), ("years of the chart", dict(year="2010")), ("box with an equation", dict(rate=9))) if "CHANGED" not in compare(**new)]
verdict(not bad, "each of the three changes is listed", "'The same words, numbers and notes' for: " + ", ".join(bad))
