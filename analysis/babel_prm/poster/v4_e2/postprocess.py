"""Finish the generated poster: native CI whiskers, dashed reference lines, no empty chart points, no zip folder entries.

  python3 analysis/babel_prm/poster/v4_e2/postprocess.py <raw.pptx> <errbars.json> <out.pptx>

pptxgenjs has no error-bar option, writes missing chart points as empty <c:v/> values (which PowerPoint may flag),
and cannot dash one series of a line chart. All three are patched here in the chart XML, so every chart stays a
native, editable PowerPoint chart. Error bars are custom literal values (the 95% CI ends): if you change a bar's
value in PowerPoint, update its whisker in Format Error Bars > Custom.
"""
import json
import re
import sys
import zipfile

RAW, EB, OUT = sys.argv[1:4]
errbars = json.load(open(EB))
DASHED = {"Anti-loop only": "sysDash", "E3·C1": "dash"}      # line-chart series (wave 2): partial / reference


def numlit(vals):
    pts = "".join(f'<c:pt idx="{i}"><c:v>{v}</c:v></c:pt>' for i, v in enumerate(vals))
    return f'<c:numLit><c:formatCode>General</c:formatCode><c:ptCount val="{len(vals)}"/>{pts}</c:numLit>'


def first_cat(xml):
    m = re.search(r"<c:cat>.*?<c:pt idx=\"0\">\s*<c:v>(.*?)</c:v>", xml, re.S)
    return m.group(1) if m else None


def unescape(s):
    return s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'")


done = {"errbars": 0, "dashed": 0, "empty_pts": 0}
zin = zipfile.ZipFile(RAW)
zout = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    if item.filename.endswith("/"):
        continue                                           # folder entries break some cloud viewers
    data = zin.read(item.filename)
    if re.match(r"ppt/charts/chart\d+\.xml$", item.filename):
        xml = data.decode("utf8")
        # 1. drop empty points (missing values) instead of writing them as blank numbers
        xml, n = re.subn(r"<c:pt idx=\"\d+\">\s*<c:v>\s*</c:v>\s*</c:pt>", "", xml)
        done["empty_pts"] += n
        # 2. CI whiskers on the single-series horizontal bar charts
        if "<c:barChart>" in xml and xml.count("<c:ser>") == 1:
            fc = first_cat(xml)
            spec = next((e for e in errbars if fc is not None and unescape(fc) == e["first"]), None)
            if spec:
                eb = ('<c:errBars><c:errBarType val="both"/><c:errValType val="cust"/><c:noEndCap val="0"/>'
                      f"<c:plus>{numlit(spec['plus'])}</c:plus><c:minus>{numlit(spec['minus'])}</c:minus>"
                      '<c:spPr><a:ln w="28575" cap="flat"><a:solidFill><a:srgbClr val="1F1F1F"/></a:solidFill>'
                      "</a:ln></c:spPr></c:errBars>")
                assert xml.count("<c:cat>") == 1
                xml = xml.replace("<c:cat>", eb + "<c:cat>", 1)
                done["errbars"] += 1
        # 3. readable custom labels on the scatter (pptxgenjs writes them with no size, i.e. ~10 pt)
        if "<c:scatterChart>" in xml:
            xml = xml.replace('<a:rPr lang="en-US" dirty="0"/>',
                              '<a:rPr lang="en-US" sz="1900" b="1" dirty="0"><a:solidFill><a:srgbClr val="1F1F1F"/></a:solidFill>'
                              '<a:latin typeface="+mn-lt"/></a:rPr>')
        # 4. dashed series in the line chart
        if "<c:lineChart>" in xml:
            def dash(m):
                ser = m.group(0)
                name = re.search(r"<c:tx>.*?<c:v>(.*?)</c:v>", ser, re.S)
                style = DASHED.get(unescape(name.group(1))) if name else None
                if not style:
                    return ser
                done["dashed"] += 1
                ser2, k = re.subn(r'<a:prstDash val="[^"]*"/>', f'<a:prstDash val="{style}"/>', ser, count=1)
                if k == 0:   # no dash element yet: add one inside the series line (after its fill)
                    ser2 = re.sub(r"(<c:spPr>\s*<a:ln[^>]*>.*?</a:solidFill>)", rf'\1<a:prstDash val="{style}"/>', ser, count=1, flags=re.S)
                return ser2
            xml = re.sub(r"<c:ser>.*?</c:ser>", dash, xml, flags=re.S)
        data = xml.encode("utf8")
    zout.writestr(item, data)
zout.close()
print("postprocessed:", done, "->", OUT)
expected = len(errbars)
if done["errbars"] != expected:
    sys.exit(f"ERROR: whiskers added to {done['errbars']} charts, expected {expected}")
