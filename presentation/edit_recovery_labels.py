from pptx import Presentation
from pptx.enum.text import PP_ALIGN

PATH = r"slide_lastest_5521(2).pptx"
prs = Presentation(PATH)
slide = prs.slides[7]


def replace_text(shape, lines):
    tf = shape.text_frame
    base = None
    for para in tf.paragraphs:
        if para.runs:
            base = para.runs[0].font
            break
    tf.clear()
    for index, line in enumerate(lines):
        para = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        para.alignment = PP_ALIGN.LEFT
        para.line_spacing = 1.0
        run = para.add_run()
        run.text = line
        if base is not None:
            run.font.name = base.name
            run.font.size = base.size
            run.font.bold = base.bold
            try:
                run.font.color.rgb = base.color.rgb
            except Exception:
                pass


for shape in slide.shapes:
    if not shape.has_text_frame:
        continue
    text = shape.text
    if text == "claimSide()":
        replace_text(shape, ["Claim check"])
    elif text.startswith("Refuses a claim after T"):
        replace_text(shape, ["Stops an expired or duplicate claim", "before any gas is spent."])
    elif text == "refundSide()":
        replace_text(shape, ["Refund check"])
    elif text.startswith("Requires now ≥ T"):
        replace_text(shape, ["Only the original sender can refund,", "and only after expiry."])
    elif text == "recoverLocks()":
        replace_text(shape, ["Leftover recovery"])
    elif text.startswith("Scans Locked events"):
        replace_text(shape, ["Finds forgotten locks in events", "and refunds the expired ones."])

prs.save(PATH)
print("saved", PATH)
