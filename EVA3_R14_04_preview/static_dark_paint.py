"""Static preview only. Resolve SVG paint explicitly for renderer limitations."""
from pathlib import Path
from bs4 import BeautifulSoup
def apply(file):
    s=BeautifulSoup(file.read_text(),"html.parser")
    dark="dark" in s.body.get("class",[])
    normal,disabled,selected=("#e0e3ea","#9aa3b0","#f0f5ff") if dark else ("#384451","#69737e","#263e59")
    count=0
    for svg in s.select("svg.chrome-glyph,svg.ui-glyph"):
        button=svg.find_parent("button")
        ink=disabled if button and button.has_attr("disabled") else selected if button and (button.get("aria-pressed")=="true" or button.get("aria-expanded")=="true") else normal
        svg["stroke"]=ink;svg["color"]=ink
        svg["style"]=svg.get("style","")+";stroke:"+ink+" !important"
        if button and button.has_attr("disabled"):button["style"]=button.get("style","")+";opacity:.8 !important"
        for part in svg.find_all(["path","rect","circle","line","polyline","ellipse"]):
            if part.get("stroke") in (None,"currentColor"):
                part["stroke"]=ink;part["style"]=part.get("style","")+";stroke:"+ink+" !important"
            if part.get("fill")=="currentColor":
                part["fill"]=ink;part["style"]=part.get("style","")+";fill:"+ink+" !important"
        count+=1
    file.write_text(str(s));return count
if __name__=="__main__":print(apply(Path(__file__).with_name("static-preview-dark.html")))
