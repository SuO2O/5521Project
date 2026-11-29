from pptx import Presentation

PATH = r"slide_lastest_5521(2).pptx"
prs = Presentation(PATH)
slide = prs.slides[7]

removed = []
for shape in list(slide.shapes):
    text = shape.text.strip() if shape.has_text_frame else ""
    is_leftover_text = text in {"Leftover recovery", "[lib/recover.js]"} or text.startswith("Finds forgotten locks")
    is_leftover_box = (
        not text
        and round(shape.left / 914400, 2) == 8.52
        and round(shape.top / 914400, 2) == 3.5
        and round(shape.width / 914400, 2) == 3.7
    )
    if is_leftover_text or is_leftover_box:
        removed.append((shape.name, text))
        shape._element.getparent().remove(shape._element)

notes = slide.notes_slide.notes_text_frame
notes.text = (
    "Each chain is read independently, labelled as claimable or refundable, and only then "
    "compared off-chain to check the hashlock and mirrored roles. The claim and refund commands "
    "check the window and the caller before spending gas, and a refund can wait for expiry."
)

prs.save(PATH)
print("removed", removed)
