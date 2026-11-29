"""Build the COMP5521 2026 HTLC presentation (4 slides, 16:9, dark theme)."""
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BG = RGBColor.from_string("0F1420")
CARD = RGBColor.from_string("182031")
CARD2 = RGBColor.from_string("1E2739")
LINE = RGBColor.from_string("2B3651")
TEXT = RGBColor.from_string("E7ECF5")
MUTED = RGBColor.from_string("95A3BB")
ACCENT = RGBColor.from_string("4F9CFF")
OK = RGBColor.from_string("37C98A")
WARN = RGBColor.from_string("F0B429")
ERR = RGBColor.from_string("FF6B6B")
MONO = "Consolas"
FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def txt(slide, x, y, w, h, text, size=14, color=TEXT, bold=False, font=FONT,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None, after=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    for index, line in enumerate(str(text).split("\n")):
        para = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing:
            para.line_spacing = spacing
        para.space_after = Pt(after)
        run = para.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = font
    return box


def card(slide, x, y, w, h, fill=CARD, line=LINE, radius=0.06, width=0.75):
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


def pill(slide, x, y, w, h, text, fill=ACCENT, color=BG, size=9.5, bold=True, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = 0.5
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = tf.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    return shape


def circle(slide, x, y, d, text, fill=ACCENT, color=BG, size=11):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = tf.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = True
    run.font.color.rgb = color
    run.font.name = FONT
    return shape


def arrow(slide, x1, y1, x2, y2, color=ACCENT, width=1.4, head=True):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if head:
        ln = conn.line._get_or_add_ln()
        tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
        ln.append(tail)


def header(slide, title, subtitle, number):
    txt(slide, 0.55, 0.26, 9.5, 0.3, "COMP5521 2026  ·  CROSS-CHAIN HTLC SWAP", 9.5, ACCENT, bold=True)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.58), Inches(0.55), Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    txt(slide, 0.55, 0.68, 12.2, 0.6, title, 29, TEXT, bold=True)
    txt(slide, 0.55, 1.26, 12.2, 0.35, subtitle, 13, MUTED)
    txt(slide, 12.3, 7.05, 0.5, 0.3, str(number), 9.5, MUTED, align=PP_ALIGN.RIGHT)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------- slide 1
slide = prs.slides.add_slide(prs.slide_layouts[6])
background(slide)
header(slide,
       "1 · System design",
       "One secret, two escrows, two chains — MST on Ethereum Sepolia ⇄ ETH on Arbitrum Sepolia",
       1)

for x, name, contract, address, asset, holder, flow in (
    (0.55, "Ethereum Sepolia", "ERC20HTLC", "0x32b4…46d2", "1 MST", "held for Bob", "Alice  →  Bob"),
    (6.05, "Arbitrum Sepolia", "ETHHTLC", "0xbf66…c723", "0.001 ETH", "held for Alice", "Bob  →  Alice"),
):
    card(slide, x, 1.75, 3.3, 4.35)
    txt(slide, x + 0.18, 1.88, 3.0, 0.3, name, 13.5, TEXT, bold=True)
    card(slide, x + 0.18, 2.28, 2.94, 0.66, fill=CARD2)
    txt(slide, x + 0.3, 2.33, 2.7, 0.28, contract, 11.5, ACCENT, bold=True, font=MONO)
    txt(slide, x + 0.3, 2.6, 2.7, 0.25, address, 8, MUTED, font=MONO)
    txt(slide, x + 0.18, 3.08, 1.6, 0.3, "escrow holds", 9.5, MUTED)
    txt(slide, x + 0.18, 3.3, 2.9, 0.5, asset, 24, TEXT, bold=True)
    txt(slide, x + 0.18, 3.82, 2.9, 0.3, holder, 10, MUTED)
    txt(slide, x + 0.18, 4.25, 2.9, 0.3, flow, 11, TEXT, bold=True)
    pill(slide, x + 0.18, 4.72, 0.85, 0.28, "Active", OK, BG)
    pill(slide, x + 1.1, 4.72, 0.9, 0.28, "Claimed", CARD2, MUTED, line=LINE)
    pill(slide, x + 2.07, 4.72, 0.95, 0.28, "Refunded", CARD2, MUTED, line=LINE)
    txt(slide, x + 0.18, 5.12, 2.95, 0.8,
        "claim: recipient, before T\nrefund: sender, at/after T", 8.8, MUTED, spacing=1.1)

pill(slide, 4.0, 1.85, 1.9, 0.46, "H = keccak256(s)", ACCENT, BG, 9.5)

steps = [
    ("1", "Alice locks 1 MST\n(T_mst)", 2.75),
    ("2", "Bob locks 0.001 ETH\n(T_eth)", 3.45),
    ("3", "Alice claims ETH\n→ s becomes public", 4.15),
    ("4", "Bob claims MST\nwith s", 4.85),
]
for number, label, y in steps:
    circle(slide, 4.05, y, 0.32, number, ACCENT, BG, 10.5)
    txt(slide, 4.45, y - 0.02, 1.5, 0.62, label, 8.8, TEXT, spacing=1.05)

card(slide, 9.55, 1.75, 3.2, 4.35)
txt(slide, 9.72, 1.88, 2.9, 0.3, "Why it is atomic", 12.5, TEXT, bold=True)
txt(slide, 9.72, 2.28, 2.9, 3.6,
    "•  The same H is stored in both locks; only s with keccak256(s) = H releases either leg.\n\n"
    "•  Claim only by the recipient, only before T, only with the exact s.\n\n"
    "•  Refund only by the original sender, only at/after T.\n\n"
    "•  T_mst = MST lock + 3600 + 600;  T_eth = T_mst − 600.",
    9.8, MUTED, spacing=1.05)

card(slide, 0.55, 6.28, 12.2, 0.95, fill=CARD)
txt(slide, 0.75, 6.33, 2.2, 0.25, "Timelock ordering", 9.5, TEXT, bold=True)
bar_x, bar_w = 1.35, 9.55
bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bar_x), Inches(6.72), Inches(bar_w), Inches(0.13))
bar.adjustments[0] = 0.5
bar.fill.solid()
bar.fill.fore_color.rgb = ACCENT
bar.line.fill.background()
bar.shadow.inherit = False
margin = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bar_x + bar_w), Inches(6.72), Inches(1.35), Inches(0.13))
margin.adjustments[0] = 0.5
margin.fill.solid()
margin.fill.fore_color.rgb = WARN
margin.line.fill.background()
margin.shadow.inherit = False
txt(slide, bar_x, 6.9, 1.7, 0.22, "MST locked (t = 0)", 8.5, MUTED)
txt(slide, bar_x + bar_w - 0.55, 6.45, 1.1, 0.22, "T_eth", 8.5, TEXT, bold=True)
txt(slide, bar_x + bar_w + 0.42, 6.45, 1.0, 0.22, "T_mst", 8.5, TEXT, bold=True)
txt(slide, bar_x + bar_w, 6.9, 1.4, 0.22, "margin", 8.5, WARN, bold=True)
txt(slide, 4.7, 6.9, 6.0, 0.22, "T_eth = T_mst − margin   ·   claim < T < refund", 8.5, MUTED)

notes(slide,
      "We swap MST on Ethereum Sepolia for ETH on Arbitrum Sepolia using two HTLC escrows. "
      "Alice generates a secret s and locks MST for Bob with hashlock H = keccak256(s). "
      "Bob locks ETH for Alice with the same H. Because both locks use the same hash, only the "
      "same s can release either leg. Alice claims the ETH before its deadline, which publishes s; "
      "Bob then claims the MST with it. The deadlines are ordered: the MST expires 600 seconds "
      "after the ETH, so Bob always has a window. If anything stalls, each sender refunds after "
      "expiry. The chains never talk to each other; the shared secret is the atomicity.")

# ---------------------------------------------------------------- slide 2
slide = prs.slides.add_slide(prs.slide_layouts[6])
background(slide)
header(slide,
       "2 · Part A — the escrow contracts",
       "Two thin escrows over one shared base: ERC20HTLC for MST, ETHHTLC for native ETH",
       2)

card(slide, 0.55, 1.72, 4.95, 4.8)
txt(slide, 0.75, 1.84, 3.0, 0.3, "Swap lifecycle", 12.5, TEXT, bold=True)

nodes = {
    "None": (0.9, 2.42, CARD2, MUTED),
    "Active": (2.55, 3.3, ACCENT, BG),
    "Claimed": (4.12, 2.42, OK, BG),
    "Refunded": (4.12, 4.1, WARN, BG),
}
for label, (x, y, fill, color) in nodes.items():
    card(slide, x, y, 1.12, 0.58, fill=fill, line=None, radius=0.2)
    txt(slide, x, y + 0.13, 1.12, 0.32, label, 10.5, color, bold=True, align=PP_ALIGN.CENTER)

arrow(slide, 2.02, 2.78, 2.52, 3.36)
arrow(slide, 3.67, 3.38, 4.1, 2.9)
arrow(slide, 3.67, 3.8, 4.1, 4.28)
txt(slide, 1.62, 3.06, 0.5, 0.22, "lock", 8.5, MUTED)
txt(slide, 3.43, 2.52, 0.5, 0.22, "claim", 8.5, MUTED)
txt(slide, 3.4, 4.08, 0.65, 0.22, "refund", 8.5, MUTED)
txt(slide, 0.75, 4.95, 4.55, 1.35,
    "claim: recipient, exact s, before T\n"
    "refund: sender, at/after T\n\n"
    "A swap leaves Active exactly once, so claim and refund can never both succeed.",
    9.2, MUTED, spacing=1.12)

card(slide, 5.7, 1.72, 3.3, 4.8)
txt(slide, 5.88, 1.84, 3.0, 0.3, "Shared HTLCBase", 12.5, TEXT, bold=True)
txt(slide, 5.88, 2.24, 2.98, 2.9,
    "•  States + storage; one-way transitions\n"
    "•  Checks: state, caller, timelock, hashlock\n"
    "•  Checks-effects-interactions on every path\n"
    "•  nonReentrant on lock / claim / refund\n"
    "•  SafeERC20 payouts; custom errors\n"
    "•  Views: getSwap, isClaimable, isRefundable",
    9.6, MUTED, spacing=1.12, after=4)
pill(slide, 5.88, 5.62, 1.0, 0.26, "Solidity 0.8.20", CARD2, TEXT, 8, line=LINE)
pill(slide, 6.95, 5.62, 0.85, 0.26, "OZ 5.6.1", CARD2, TEXT, 8, line=LINE)
pill(slide, 7.87, 5.62, 0.95, 0.26, "3 mocks", CARD2, TEXT, 8, line=LINE)

card(slide, 9.2, 1.72, 3.6, 4.8)
txt(slide, 9.38, 1.84, 3.2, 0.3, "claim() — the critical path", 12.5, TEXT, bold=True)
code = (
    "if (s.state != Active)\n"
    "    revert SwapNotActive(id, s.state);\n"
    "if (msg.sender != s.recipient)\n"
    "    revert NotRecipient(msg.sender);\n"
    "if (block.timestamp >= s.timelock)\n"
    "    revert SwapExpired(id);\n"
    "if (keccak256(abi.encodePacked(preimage))\n"
    "        != s.hashlock)\n"
    "    revert InvalidPreimage();\n\n"
    "s.state = Claimed;        // effects\n"
    "_payout(s, s.recipient);  // interaction\n"
    "emit Claimed(id, preimage);"
)
card(slide, 9.32, 2.24, 3.36, 3.05, fill=CARD2)
txt(slide, 9.42, 2.32, 3.16, 2.9, code, 7.6, TEXT, font=MONO, spacing=1.0)
txt(slide, 9.38, 5.45, 3.25, 0.6, "State written before the transfer:\na re-entrant claim can never pay twice.",
    8.6, MUTED, spacing=1.05)

txt(slide, 0.55, 6.72, 12.2, 0.35,
    "ERC-20 leg: approve + safeTransferFrom / safeTransfer      ETH leg: msg.value + call{value:}      Both: nonReentrant + CEI",
    9.5, MUTED)

notes(slide,
      "Part A is two contracts sharing HTLCBase. A swap moves from None to Active on lock, and from "
      "Active to Claimed or Refunded exactly once. Claim checks that the caller is the recipient, the "
      "swap is active, the timelock has not passed, and that keccak256 of the preimage equals the "
      "hashlock; only then does it write Claimed, pay, and emit Claimed with the preimage. Refund "
      "checks the caller is the original sender and the timelock has passed. Both entry points are "
      "nonReentrant and follow checks-effects-interactions. ERC20HTLC pulls with safeTransferFrom and "
      "pays with safeTransfer; ETHHTLC takes msg.value and pays with call. Custom errors make every "
      "failure readable.")

# ---------------------------------------------------------------- slide 3
slide = prs.slides.add_slide(prs.slide_layouts[6])
background(slide)
header(slide,
       "3 · Part B — scripts and recovery",
       "B1 deploy · B2 swap · B3 observe · B4 recover — one Node.js toolkit",
       3)

chevrons = [
    ("B1 · Deploy + config", "1F3A5F"),
    ("B2 · Swap coordinator", "27507F"),
    ("B3 · Observe + verify", "2F66A0"),
    ("B4 · Recover leftovers", "3B7DC4"),
]
for index, (label, shade) in enumerate(chevrons):
    x = 0.55 + index * 2.92
    shape = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(1.7), Inches(3.12), Inches(0.58))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(shade)
    shape.line.fill.background()
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = tf.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = label
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = TEXT
    run.font.name = FONT

card(slide, 0.55, 2.5, 12.2, 2.0)
txt(slide, 0.75, 2.6, 10.5, 0.3, "npm run swap — five verified transactions, one command", 11, TEXT, bold=True)
flow = [
    ("1", "Generate s, H"),
    ("2", "Approve + lock MST (T_mst)"),
    ("3", "Verify 7 fields"),
    ("4", "Lock ETH (T_eth = T_mst − margin)"),
    ("5", "Claim ETH → s public"),
    ("6", "Claim MST with s"),
]
for index, (number, label) in enumerate(flow):
    x = 0.75 + index * 2.0
    card(slide, x, 3.0, 1.8, 1.22, fill=CARD2)
    circle(slide, x + 0.1, 3.1, 0.28, number, ACCENT, BG, 8.5)
    txt(slide, x + 0.44, 3.08, 1.28, 0.9, label, 8.4, TEXT, spacing=1.02)
    if index < len(flow) - 1:
        arrow(slide, x + 1.82, 3.6, x + 1.98, 3.6, MUTED, 1.0)

card(slide, 0.55, 4.72, 6.2, 1.9)
txt(slide, 0.75, 4.8, 3.0, 0.28, "Operate", 11, TEXT, bold=True)
rows = [
    ("npm run deploy", "deploy both escrows, write .env"),
    ("npm run status", "read both legs, deadlines, balances"),
    ("npm run claim / refund", "recipient before T; sender after T"),
    ("npm run recover", "scan Locked events, refund expired"),
]
for index, (command, description) in enumerate(rows):
    y = 5.14 + index * 0.34
    txt(slide, 0.78, y, 1.95, 0.28, command, 8.6, ACCENT, bold=True, font=MONO)
    txt(slide, 2.78, y, 3.8, 0.28, description, 8.8, MUTED)

card(slide, 6.95, 4.72, 5.8, 1.9)
txt(slide, 7.15, 4.8, 3.0, 0.28, "Safety rails", 11, TEXT, bold=True)
txt(slide, 7.15, 5.14, 5.4, 1.35,
    "•  Preflight: balances, allowance, chain ids, addresses\n"
    "•  7-field verification before the second lock\n"
    "•  Simulate / refuse invalid actions before spending gas\n"
    "•  Confirmations + NonceManager; Claimed event decoded",
    8.8, MUTED, spacing=1.15, after=2)

txt(slide, 0.55, 6.78, 12.2, 0.3,
    "Live:  Sepolia ERC20HTLC 0x32b4…46d2   ·   Arbitrum ETHHTLC 0xbf66…c723   ·   MST 0xc32d…79E8",
    8.8, MUTED, font=MONO)

notes(slide,
      "Part B is the Node.js side. B1 deploys both escrows and writes their addresses to .env. "
      "B2 runs the whole swap: generate the secret and hashlock, approve and lock MST, read back "
      "seven fields to verify, lock ETH with the deadline derived from the MST deadline, claim ETH, "
      "decode the preimage from the Claimed event, then claim MST. B3 reads both chains and reports "
      "state, deadlines and verification. B4 refuses invalid actions before spending gas, supports "
      "waiting for expiry, and includes a leftover scanner that finds forgotten locks from Locked "
      "events and refunds expired ones. The same protocol rules are shared with the browser UI "
      "through htlc-core.")

# ---------------------------------------------------------------- slide 4
slide = prs.slides.add_slide(prs.slide_layouts[6])
background(slide)
header(slide,
       "4 · Test results and limitations",
       "91 automated tests, a live two-chain demo — and the parts we would harden next",
       4)

card(slide, 0.55, 1.72, 2.2, 4.6)
txt(slide, 0.7, 2.05, 1.9, 0.95, "91", 54, ACCENT, bold=True)
txt(slide, 0.7, 3.02, 1.9, 0.3, "tests passing", 13, TEXT, bold=True)
txt(slide, 0.7, 3.42, 1.9, 0.55, "5 suites\nnpx hardhat test", 9.2, MUTED, spacing=1.1)
txt(slide, 0.7, 4.35, 1.9, 1.4, "Local Hardhat\nnetwork — no\npublic testnet\nrequired.", 8.8, MUTED, spacing=1.1)

card(slide, 2.95, 1.72, 4.05, 4.6)
txt(slide, 3.12, 1.84, 3.7, 0.3, "Tests per suite", 11.5, TEXT, bold=True)
data = CategoryChartData()
data.categories = ["ERC-20 escrow", "ETH escrow", "Cross-chain", "Shared rules", "Recovery"]
data.add_series("Tests", (32, 30, 18, 7, 4))
chart_frame = slide.shapes.add_chart(
    XL_CHART_TYPE.BAR_CLUSTERED, Inches(3.02), Inches(2.22), Inches(3.9), Inches(3.9), data)
chart = chart_frame.chart
chart.has_legend = False
chart.has_title = False
chart.font.name = FONT
chart.font.size = Pt(9)
chart.font.color.rgb = MUTED
plot = chart.plots[0]
plot.gap_width = 55
plot.has_data_labels = True
labels = plot.data_labels
labels.font.size = Pt(10)
labels.font.bold = True
labels.font.color.rgb = TEXT
labels.position = XL_LABEL_POSITION.OUTSIDE_END
series = plot.series[0]
series.format.fill.solid()
series.format.fill.fore_color.rgb = ACCENT
series.format.line.fill.background()
chart.value_axis.visible = False
chart.value_axis.has_major_gridlines = False
chart.value_axis.minimum_scale = 0
chart.value_axis.maximum_scale = 38
chart.category_axis.tick_labels.font.size = Pt(9)
chart.category_axis.tick_labels.font.color.rgb = MUTED
chart.category_axis.format.line.color.rgb = LINE

card(slide, 7.2, 1.72, 5.55, 4.6)
txt(slide, 7.38, 1.84, 5.2, 0.3, "Limitations", 12.5, TEXT, bold=True)
txt(slide, 7.38, 2.24, 5.2, 2.4,
    "•  Testnet only, unaudited — disposable keys, no production funds.\n\n"
    "•  Trusted coordinator — the chains share only the secret; no light client or relayer proof.\n\n"
    "•  Client state — the preimage and swap ids live in one browser's localStorage.\n\n"
    "•  Operations — free RPCs rate-limit, gas is real, recovery is manual (button / CLI).",
    9.6, MUTED, spacing=1.08)
txt(slide, 7.38, 4.95, 5.2, 0.25, "NEXT STEPS", 8.5, ACCENT, bold=True)
txt(slide, 7.38, 5.2, 5.2, 1.0,
    "Relayer or light-client proof · multi-token (fee-on-transfer) · WalletConnect · gasless demo",
    9.2, MUTED, spacing=1.1)

txt(slide, 0.55, 6.6, 12.2, 0.3,
    "Verified: local Hardhat suite  ·  live Sepolia + Arbitrum swaps  ·  UI checked with a stub wallet",
    9.2, MUTED)

notes(slide,
      "The suite has 91 tests: 32 for the ERC-20 escrow, 30 for the ETH escrow, 18 for the "
      "cross-chain protocol, 7 for the shared rules, and 4 for leftover recovery. They run on a "
      "local Hardhat network, so no testnet is needed. We also deployed and completed swaps on the "
      "real testnets and checked the UI with a stub wallet. Limitations: it is testnet-only and "
      "unaudited; the two chains are linked only by the secret, so a coordinator is trusted; the "
      "secret and ids live in one browser; and free RPC endpoints rate-limit, so recovery is manual. "
      "Next steps are a relayer or light client, multi-token support, and WalletConnect.")

prs.core_properties.title = "COMP5521 2026 — Cross-chain HTLC swap"
prs.core_properties.subject = "MST on Ethereum Sepolia ⇄ ETH on Arbitrum Sepolia"
prs.core_properties.author = "COMP5521 group"

prs.save(r"C:\Workspace\IT\5521\5521Project\presentation\COMP5521-2026-HTLC.pptx")
print("saved")




