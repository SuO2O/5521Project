from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

SRC = r"slide_lastest_5521(1).pptx"
DST = r"slide_lastest_5521(2).pptx"

GREEN = RGBColor.from_string("004E1A")
MINT = RGBColor.from_string("D5ECE2")
PALE = RGBColor.from_string("F5F8F1")
BODY = RGBColor.from_string("203A28")
BORDER = RGBColor.from_string("008A32")
BORDER2 = RGBColor.from_string("8EA568")
BEIGE = RGBColor.from_string("E5EBD8")
WHITE = RGBColor.from_string("FFFFFF")
FONT = "Times New Roman"

prs = Presentation(SRC)


def white_background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE


def rect(slide, x, y, w, h, fill, line, width=1.125, radius=0.05):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(width)
    shape.shadow.inherit = False
    return shape


def text(slide, x, y, w, h, lines, size=16.5, color=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = anchor
    for index, line in enumerate(lines):
        para = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = spacing
        if isinstance(line, str):
            parts = [(line, bold)]
        else:
            parts = []
            for part in line:
                if isinstance(part, str):
                    parts.append((part, bold))
                else:
                    parts.append(part)
        for part, part_bold in parts:
            run = para.add_run()
            run.text = part
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = part_bold
            run.font.color.rgb = color
    return box


def arrow(slide, x1, y1, x2, y2, color=GREEN, width=1.875):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    ln = conn.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")


def header(slide, title, section="03"):
    white_background(slide)
    cover = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    cover.fill.solid()
    cover.fill.fore_color.rgb = WHITE
    cover.line.fill.background()
    cover.shadow.inherit = False
    text(slide, 1.47, 0.46, 11.65, 0.62, [title], size=32, color=GREEN, bold=True)
    tab = rect(slide, 0.44, 0.23, 0.85, 0.85, GREEN, None, radius=0.18)
    tf = tab.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = tf.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = section
    run.font.name = "Arial Black"
    run.font.size = Pt(28)
    run.font.color.rgb = WHITE
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.44), Inches(1.17), Inches(12.46), Inches(0.02))
    rule.fill.solid()
    rule.fill.fore_color.rgb = GREEN
    rule.line.fill.background()
    rule.shadow.inherit = False


def box_text(slide, x, y, w, h, heading, body_lines, heading_size=20.2, body_size=16.5,
             fill=MINT, border=BORDER, dark=False, tag=None, body_spacing=1.0):
    rect(slide, x, y, w, h, fill, border)
    color = WHITE if dark else GREEN
    body_color = WHITE if dark else BODY
    tag_width = 1.05 if tag else 0
    text(slide, x + 0.24, y + 0.09, w - 0.48 - tag_width, 0.4, [heading], size=heading_size, color=color, bold=True)
    if tag:
        text(slide, x + w - 1.22, y + 0.16, 1.0, 0.22, [tag], size=9.5, color=color, align=PP_ALIGN.RIGHT)
    text(slide, x + 0.24, y + 0.47, w - 0.48, h - 0.52, body_lines, size=body_size, color=body_color,
         spacing=body_spacing)


# ---------------------------------------------------------------- slide 7
slide = prs.slides.add_slide(prs.slide_layouts[6])
header(slide, "Deploying and Running the Swap")

box_text(
    slide, 0.44, 1.49, 6.01, 1.12,
    "B1 · Sepolia deployment",
    [[('deployHtlc("sepolia")', True), (" checks the RPC chain id, deploys", False)],
     [("ERC20HTLC", True), (" and writes its address to .env.", False)]],
)
box_text(
    slide, 6.89, 1.49, 6.01, 1.12,
    "B1 · Arbitrum deployment",
    [[('deployHtlc("arbitrum")', True), (" checks the chain id, deploys", False)],
     [("ETHHTLC", True), (" and writes its address to .env.", False)]],
)
box_text(
    slide, 3.54, 3.12, 6.25, 1.0,
    "B2 · executeSwap()", 
    [[("One secret ", False), ("s", True), (" + hashlock ", False), ("H", True),
      (" → lock MST → verify → lock ETH → claim ETH → claim MST.", False)]],
    heading_size=20.2, body_size=15.5, fill=GREEN, border=None, dark=True, tag="[protocol.js]",
)
box_text(
    slide, 0.44, 4.5, 6.01, 1.1,
    "verifyLock()",
    ["Reads getSwap; checks state, sender, recipient, token,",
     "amount, hashlock and timelock — 7 fields."],
    heading_size=19.5, fill=BEIGE, border=BORDER2, tag="[protocol.js]",
)
box_text(
    slide, 6.89, 4.5, 6.01, 1.1,
    "sendTransaction()",
    ["Waits CONFIRMATIONS blocks; returns the hash,",
     "block number and explorer link."],
    heading_size=19.5, fill=BEIGE, border=BORDER2, tag="[tx.js]",
)
box_text(
    slide, 4.35, 5.95, 4.62, 0.9,
    "Both locks verified",
    ["Swap ids, preimage and hashlock are saved to .env."],
    heading_size=20.2, body_size=14.5,
)

arrow(slide, 3.7, 2.61, 3.7, 3.1)
arrow(slide, 9.6, 2.61, 9.6, 3.1)
arrow(slide, 4.25, 4.12, 3.6, 4.48)
arrow(slide, 9.05, 4.12, 9.7, 4.48)
arrow(slide, 3.6, 5.6, 5.1, 5.93)
arrow(slide, 9.7, 5.6, 8.2, 5.93)

slide.notes_slide.notes_text_frame.text = (
    "Part B is the off-chain coordinator — the chains never talk to each other. "
    "B1 connects to each chain with connectChain, which checks the RPC's chain id, and deployHtlc "
    "deploys the right escrow and saves its address to .env. B2 is one command, executeSwap: it "
    "creates one secret and hashlock, preflights balances, approves and locks the MST, verifies "
    "seven fields, then locks ETH with a deadline derived from the MST deadline. Alice claims the "
    "ETH to publish the secret, and Bob claims the MST with it. Every write waits for confirmations "
    "and returns a hash."
)

# ---------------------------------------------------------------- slide 8
slide = prs.slides.add_slide(prs.slide_layouts[6])
header(slide, "Observing and Recovering")

rect(slide, 0.44, 1.49, 12.46, 4.48, PALE, BORDER2)

pipeline = [
    (0.72, "observe()", ["chain + swapId:", "latest block/time + getSwap."], "[protocol.js]"),
    (3.68, "classify()", ["claimable / refundable /", "expired labels."], "[htlc-core.js]"),
    (6.64, "validActions()", ["claim / refund / none", "+ responsible role."], "[protocol.js]"),
    (9.60, "compareObservations()", ["same hashlock + mirrored", "roles — off-chain only."], "[protocol.js]"),
]
for x, heading, body, tag in pipeline:
    rect(slide, x, 1.82, 2.78, 1.2, MINT, BORDER)
    text(slide, x + 0.18, y if False else 1.9, 2.42, 0.28, [heading], size=13.5, color=GREEN, bold=True)
    text(slide, x + 0.18, 2.22, 2.42, 0.55, body, size=11.8, color=BODY, spacing=1.0)
    text(slide, x + 1.68, 2.76, 0.95, 0.18, [tag], size=7.8, color=GREEN, align=PP_ALIGN.RIGHT)

for left, right in ((0.72, 3.68), (3.68, 6.64), (6.64, 9.60)):
    arrow(slide, left + 2.78, 2.42, right - 0.03, 2.42, width=1.2)

text(slide, 0.72, 3.12, 11.9, 0.28, ["Two independent reads; the comparison happens only after both."],
     size=12.5, color=RGBColor.from_string("405344"))

bottom = [
    (0.72, "claimSide()", ["Refuses a claim after T or a", "second claim — before gas."], "[protocol.js]"),
    (4.62, "refundSide()", ["Requires now ≥ T and the", "original sender; refunds them."], "[protocol.js]"),
    (8.52, "recoverLocks()", ["Scans Locked events; refunds", "expired leftovers (dry-run first)."], "[lib/recover.js]"),
]
for x, heading, body, tag in bottom:
    box_text(slide, x, 3.5, 3.7, 1.55, heading, body, heading_size=16.5, body_size=13.0,
             fill=BEIGE, border=BORDER2, tag=tag)

text(slide, 0.72, 5.18, 11.9, 0.28,
     ["B3 decides what is valid; B4 refuses or refunds accordingly."],
     size=12.5, color=RGBColor.from_string("405344"))

# bottom strip
rect(slide, 0.44, 6.28, 12.46, 0.7, MINT, BORDER)
text(slide, 0.68, 6.46, 2.2, 0.35, ["Recovery rules"], size=18.8, color=GREEN, bold=True)
for x in (2.95, 5.85, 9.25):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(6.45), Inches(x), Inches(6.82))
    line.line.color.rgb = BORDER2
    line.line.width = Pt(1.125)
text(slide, 3.2, 6.49, 2.55, 0.32, ["claim only before T"], size=14.5, color=BODY)
text(slide, 6.1, 6.49, 3.05, 0.32, ["refund only at/after T, sender only"], size=14.5, color=BODY)
text(slide, 9.5, 6.49, 3.2, 0.32, ["invalid actions refused before gas"], size=14.5, color=BODY)

slide.notes_slide.notes_text_frame.text = (
    "B3 reads each chain independently with observe, labels it with classify, and turns the labels "
    "into valid actions. Only afterwards does it compare the two observations — off-chain — to check "
    "the hashlock and mirrored roles. B4 handles the unhappy path: claimSide and refundSide check the "
    "window and the caller before spending gas, refund can wait for expiry, and recoverLocks scans "
    "Locked events to refund expired leftovers."
)

# move the two new slides before the current slide 7 (Test Results)
sld_ids = prs.slides._sldIdLst
ids = list(sld_ids)
new1, new2 = ids[-2], ids[-1]
target = ids[6]  # current page 7
sld_ids.remove(new1)
sld_ids.remove(new2)
index = list(sld_ids).index(target)
sld_ids.insert(index, new1)
sld_ids.insert(index + 1, new2)

prs.save(DST)
print("saved", DST, "slides", len(prs.slides))



