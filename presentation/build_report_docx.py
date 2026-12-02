from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
import re

DOC = r"REPORT.docx"
GREEN = RGBColor.from_string("1F4E3D")
DARK = RGBColor.from_string("222222")
GREY = RGBColor.from_string("666666")
CODE = RGBColor.from_string("1F3864")
AI = RGBColor.from_string("B00020")

doc = Document()

# A4 page
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.2)
section.bottom_margin = Cm(2.0)
section.left_margin = Cm(2.4)
section.right_margin = Cm(2.4)

# Base styles
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.font.color.rgb = DARK
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_after = Pt(6)

for name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
    style = doc.styles[name]
    style.font.name = "Calibri"
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = GREEN
    style.paragraph_format.space_before = Pt(12 if name != "Heading 1" else 18)
    style.paragraph_format.space_after = Pt(6)

TOKEN = re.compile(r"(`[^`]+`|\[AI\])")


def rich(paragraph, text, size=11, color=DARK, bold=False):
    for token in TOKEN.split(text):
        if not token:
            continue
        if token == "[AI]":
            run = paragraph.add_run("[AI]")
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.font.color.rgb = AI
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(size - 0.5)
            run.font.color.rgb = CODE
        else:
            run = paragraph.add_run(token)
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.bold = bold
            run.font.color.rgb = color


def body(text, space_after=6):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(space_after)
    rich(p, text)
    return p


def h1(text):
    p = doc.add_heading(text, level=1)
    for run in p.runs:
        run.font.name = "Calibri"
        run.font.size = Pt(16)
        run.font.color.rgb = GREEN
        run.bold = True
    return p


def h2(text):
    p = doc.add_heading(text, level=2)
    for run in p.runs:
        run.font.name = "Calibri"
        run.font.size = Pt(13)
        run.font.color.rgb = GREEN
        run.bold = True
    return p


def page_break():
    doc.add_page_break()


def add_page_number(paragraph):
    run = paragraph.add_run("Page ")
    run.font.name = "Calibri"
    run.font.size = Pt(8)
    run.font.color.rgb = GREY
    for instruction in ("PAGE", "NUMPAGES"):
        field = OxmlElement("w:fldSimple")
        field.set(qn("w:instr"), instruction)
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = "1"
        r.append(t)
        field.append(r)
        paragraph._p.append(field)
        if instruction == "PAGE":
            between = paragraph.add_run(" of ")
            between.font.name = "Calibri"
            between.font.size = Pt(8)
            between.font.color.rgb = GREY


# Header/footer
section.different_first_page_header_footer = True
header_para = section.header.paragraphs[0]
header_para.text = "COMP5521 2026  |  Cross-chain HTLC Swap"
header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
for run in header_para.runs:
    run.font.name = "Calibri"
    run.font.size = Pt(8)
    run.font.color.rgb = GREY

footer_para = section.footer.paragraphs[0]
footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_page_number(footer_para)

# Title page
for _ in range(6):
    doc.add_paragraph("")
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("COMP5521 2026 Project Report")
run.font.name = "Calibri"
run.font.size = Pt(26)
run.bold = True
run.font.color.rgb = GREEN

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("Cross-chain HTLC Swap")
run.font.name = "Calibri"
run.font.size = Pt(18)
run.bold = True
run.font.color.rgb = DARK

sub2 = doc.add_paragraph()
sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub2.add_run("MST on Ethereum Sepolia  ⇄  native ETH on Arbitrum Sepolia")
run.font.name = "Calibri"
run.font.size = Pt(13)
run.font.color.rgb = GREY

sub3 = doc.add_paragraph()
sub3.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub3.add_run("Task A: smart contracts   ·   Task B: cross-chain protocol and scripts   ·   Task C: browser UI")
run.font.name = "Calibri"
run.font.size = Pt(11)
run.font.color.rgb = DARK

date = doc.add_paragraph()
date.alignment = WD_ALIGN_PARAGRAPH.CENTER
date.paragraph_format.space_before = Pt(24)
run = date.add_run("29 November 2026")
run.font.name = "Calibri"
run.font.size = Pt(11)
run.font.color.rgb = GREY

page_break()

# Summary
h1("Summary")
body(
    "This report documents a cross-chain HTLC swap built for the COMP5521 2026 project. "
    "It moves beyond the single-chain Lab 4 teaching example by placing the two sides of the swap on two different testnets: "
    "Alice locks an ERC-20 token (MST) on Ethereum Sepolia, and Bob locks native ETH on Arbitrum Sepolia. "
    "Both locks use the same hashlock, which is the hash of one shared secret. Alice claims the ETH before its deadline, "
    "which reveals the secret, and Bob then uses that secret to claim the MST. If a lock is never claimed, its original "
    "sender can recover it after the deadline."
)
body(
    "The report is written in plain English. It first explains the implementation and the most important functions, "
    "then reports the test evidence, then discusses the limitations and trade-offs, and finally declares and maps all "
    "AI-assisted code. The code marking uses the tag [AI], which is explained in Section 4."
)

h1("1. Implementation and key functions")

h2("1.1 System design")
body(
    "The system has two actors and two independent escrows. Alice owns MST on Ethereum Sepolia and wants ETH on Arbitrum Sepolia. "
    "Bob owns ETH on Arbitrum Sepolia and wants MST on Sepolia. They do not trust each other, so neither should have to send "
    "their asset first without a way to recover it. The HTLC solves this with a secret and a deadline."
)
body(
    "Alice generates a random 32-byte secret `s` and computes its hash `H = keccak256(abi.encodePacked(s))`, called the hashlock. "
    "She locks MST for Bob with `H` and a deadline. Bob then locks ETH for Alice with the same `H` and an earlier deadline. "
    "Alice claims the ETH by revealing `s`; the ETH contract checks that the hash of `s` equals `H` and publishes `s` in its "
    "`Claimed` event. Bob reads `s` from that event and uses it to claim the MST before the MST deadline."
)
body(
    "Each escrow has four states: `None` (no swap), `Active` (asset locked), `Claimed` (paid to the recipient) and `Refunded` "
    "(returned to the sender). A swap moves from `None` to `Active` once, and then to exactly one of `Claimed` or `Refunded`. "
    "That terminal transition is what makes a claim and a refund mutually exclusive."
)
body(
    "The deadlines are deliberately ordered. The MST deadline is the MST lock time plus the timelock plus a safety margin. "
    "The ETH deadline is derived from the MST deadline, not from its own lock time: `T_eth = T_mst − margin`. This means the "
    "MST always expires exactly the margin after the ETH, however long Bob waits before locking. If the remaining ETH window "
    "would be shorter than a minute, the ETH lock is refused."
)
body(
    "The two contracts never communicate. There is no bridge, oracle or light client. The only link is the shared secret, "
    "which is carried off-chain by the scripts or by the user. This is a deliberate design choice and also the main trust "
    "assumption; it is discussed in Section 3."
)

h2("1.2 The smart contracts")
body(
    "`contracts/HTLCBase.sol` [AI] is an abstract contract that contains everything the two escrows share. It defines the "
    "`Swap` record and the `SwapState` enum, the internal `_swaps` mapping, the events `Locked`, `Claimed` and `Refunded`, "
    "all custom errors, and the state machine. Its `_createSwap` function validates the swap id, recipient, amount, hashlock, "
    "timelock and duplicate id, writes the swap as `Active`, calls the asset-specific deposit hook and emits `Locked`. Its "
    "`claim` function checks that the swap exists and is `Active`, that the caller is the recipient, that the deadline has not "
    "passed and that the preimage matches the hashlock. It then writes `Claimed`, pays the recipient and emits `Claimed` with "
    "the preimage. Its `refund` function checks that the caller is the original sender and that the deadline has passed, then "
    "writes `Refunded`, pays the sender and emits `Refunded`. The views `getSwap`, `isClaimable` and `isRefundable` let "
    "off-chain clients ask what is valid right now."
)
body(
    "`contracts/ERC20HTLC.sol` [AI] is the MST escrow on Ethereum Sepolia. Its `lock` function rejects a zero token address, "
    "checks the sender's allowance with a clear `InsufficientAllowance` error, and then calls the shared `_createSwap`. Its "
    "`_deposit` hook pulls the tokens with `safeTransferFrom`, and its `_payout` hook sends them with `safeTransfer`. "
    "The allowance check gives a precise error before any state is written, while `SafeERC20` remains the authoritative "
    "transfer check."
)
body(
    "`contracts/ETHHTLC.sol` [AI] is the native-ETH escrow on Arbitrum Sepolia. Its `lock` function is payable, rejects "
    "`msg.value == 0`, and records `msg.value` with `token = address(0)`. The `_deposit` hook is intentionally empty because "
    "the ETH arrived with the call itself; there is nothing left to pull. The `_payout` hook uses `call{value:}` and reverts "
    "with `EthTransferFailed` if the recipient rejects the ETH. The contract has no `receive()` or `fallback()`, so a plain "
    "ETH transfer to it reverts; ETH can only enter through a valid `lock`."
)
body(
    "The test-only contracts in `contracts/mocks/` [AI] provide a controllable ERC-20 (`TestMST`), a recipient that tries to "
    "re-enter `claim` from its ETH callback (`ReentrantReceiver`), and a recipient that rejects ETH (`RejectingRecipient`). "
    "These make the two hardest ETH behaviours deterministic in the local tests."
)
body(
    "The security properties are implemented on purpose. Claim and refund follow checks-effects-interactions: the terminal "
    "state is written before the external token or ETH transfer. Both are `nonReentrant`, and so is `lock`. Token movements "
    "use OpenZeppelin `SafeERC20`; ETH uses a low-level `call` with an explicit success check. Every failure has a custom error, "
    "and there is no admin, pause or upgrade function."
)

h2("1.3 The off-chain coordinator")
body(
    "`scripts/lib/config.js` [AI] defines the two chains and the roles. Alice is the MST sender and the ETH recipient; Bob is "
    "the ETH sender and the MST recipient. It also provides the default amounts, timelock, margin and confirmation count, and "
    "normalises chain aliases such as `eth` and `arb`."
)
body(
    "`scripts/lib/chain.js` [AI] connects to a chain. `openProvider` reads the RPC URL from `.env`, creates an ethers provider "
    "and checks the endpoint's chain id before anything is signed. It then builds Alice's and Bob's wallets, verifies that each "
    "private key derives the configured address, and wraps each wallet in a `NonceManager`. `connectChain` attaches the escrow "
    "and token contracts and checks that code exists at both addresses."
)
body(
    "`scripts/lib/deploy.js` [AI] deploys one escrow. `deployHtlc` checks the deployer's gas balance, deploys the correct "
    "artifact, waits for confirmations, verifies that the transaction succeeded and that code exists at the new address, and "
    "writes the address to `.env` through `scripts/lib/envFile.js` [AI]. The `.env` writer replaces only the requested keys and "
    "preserves comments and unrelated values."
)
body(
    "`scripts/lib/tx.js` [AI] is the transaction layer. `sendTransaction` waits for the configured number of confirmations, "
    "checks the receipt status, fetches the block timestamp and returns a summary with the hash, block number, gas used and "
    "explorer link. `findEvent` parses the receipt logs and returns the first event with a given name, which is how the "
    "coordinator reads the revealed preimage from the ETH `Claimed` event."
)
body(
    "`scripts/lib/protocol.js` [AI] is the coordinator itself. `executeSwap` performs the whole happy path. It first checks "
    "that the two handles are the ERC-20 and ETH escrows on different chains. It generates the preimage and hashlock, parses "
    "the amounts, computes the two deadlines, and runs a preflight check of balances and gas. It approves the MST only when "
    "the allowance is short, locks the MST as Alice, and reads the lock back with `verifyLock`. That function compares seven "
    "fields: state, sender, recipient, token, amount, hashlock and timelock. Only after the MST lock matches does the script "
    "lock ETH as Bob. It verifies the ETH lock the same way, claims the ETH as Alice, reads the preimage from the `Claimed` "
    "event, checks that it matches the hashlock, and claims the MST as Bob with that value. Finally it reads both legs again "
    "and saves the preimage, hashlock and both swap ids to `.env`."
)
body(
    "`scripts/lib/protocol.js` [AI] also provides the observation and failure functions. `observe` takes one snapshot of one "
    "chain: its latest block and timestamp, the decoded swap and the labels from `classify`. `classify` turns the state and "
    "deadline into `claimable`, `refundable`, `expired` and `secondsToExpiry`. `validActions` turns those labels into `claim`, "
    "`refund` or `none` with the responsible role, and `compareObservations` compares the two snapshots off-chain: the same "
    "hashlock, mirrored recipients and both legs created. `claimSide` and `refundSide` check the state, deadline, caller and "
    "preimage before sending anything, and raise a typed `ProtocolRefusal` when the action is not valid."
)
body(
    "The command-line entry points are `scripts/swap.js`, `status.js`, `claim.js`, `refund.js`, `recover.js`, "
    "`deployERC20HTLC.js`, `deployETHHTLC.js` and `generateSwapParams.js` [AI]. Each has a small `main` that parses arguments, "
    "connects the chains, calls the coordinator and prints a readable report. `recover.js` [AI] and `scripts/lib/recover.js` "
    "[AI] are an extra utility: they find the escrow's deployment block, scan `Locked` events, and refund only the expired "
    "locks whose ids were lost. This is useful operationally but is not part of the core HTLC protocol."
)

h2("1.4 The browser interface")
body(
    "`web/index.html`, `web/app.js` and `web/style.css` [AI] form a single-page MetaMask interface. The page shows the secret, "
    "the two lock cards, the two actors, the two chains and an activity log. It reads both chains through the local server's "
    "read-only RPC proxy, so it can display Sepolia and Arbitrum at the same time even though MetaMask is connected to only one "
    "network. `web/htlc-core.js` [AI] contains the hashlock, decoding, classification and formatting rules shared with the "
    "command-line tools, so the page and the scripts agree on what `claimable` and `refundable` mean."
)
body(
    "The acting account is chosen with the Act as Alice / Bob buttons. The page signs with that account's address explicitly, "
    "using `provider.getSigner(address)`, so it can sign as Bob even while MetaMask's own menu shows Alice. Only the acting "
    "account's currently valid actions are shown, with a detailed result banner under the buttons: the fingerprint comparison, "
    "the preimage and hashlock, the transaction hash and the deadline. Demo mode deliberately shows every action so an expired "
    "or duplicate claim can be demonstrated against the contract. The Refund held MST button uses the same event-scanning "
    "recovery idea as the extra recovery tool."
)
body(
    "`scripts/serveWeb.js` [AI] is the local server. It serves the page, exposes a public configuration endpoint, and proxies "
    "read-only RPC calls so the browser never receives the RPC API key. It is a development server, not a production dApp "
    "deployment."
)

h2("1.5 Design choices")
body(
    "The contracts are split into a shared base and two thin asset adapters because the state machine is identical for MST "
    "and ETH, while the asset movement is not. The base is auditable in one place; the ERC-20 adapter uses `SafeERC20` and the "
    "ETH adapter uses `call{value:}`. The alternative, one contract with an `AssetType` branch, is what Lab 4 does; the split "
    "keeps that branch out of the critical claim and refund path."
)
body(
    "The refund function is the biggest functional addition over Lab 4, which explicitly has no refund and warns that expired "
    "assets remain locked. The margin is the second addition: it gives Bob a window after Alice's ETH claim. Coordination is "
    "off-chain because a real cross-chain proof would require a bridge, an oracle or a light client, each with a different "
    "trust and cost profile."
)

page_break()
h1("2. Tests and results")

h2("2.1 Test coverage")
body(
    "The project has 91 automated tests, all running on the local Hardhat network. The ERC-20 escrow suite in "
    "`test/ERC20HTLC.js` [AI] has 32 tests covering A1, A3, A4 and A5. The ETH escrow suite in `test/ETHHTLC.js` [AI] has 30 "
    "tests covering A2, A3, A4 and A5. The cross-chain coordinator suite in `test/CrossChainProtocol.js` [AI] has 18 tests "
    "covering the successful swap, the timeout path and independent observation. The extra recovery suite in `test/Recover.js` "
    "[AI] has 4 tests, and the shared-rule suite in `test/HtlcCore.js` [AI] has 7 tests. The total is 32 + 30 + 18 + 4 + 7 = 91."
)
body(
    "The contract tests are not only happy-path tests. They check the lock record and event, duplicate ids, zero id, zero "
    "recipient, zero token, zero amount, zero hashlock, a past timelock, insufficient allowance and insufficient balance. "
    "They check that a claim pays the recipient and publishes the preimage, that a claim succeeds one second before the "
    "deadline, that it reverts exactly at the deadline and after it, that a non-recipient cannot claim, that a wrong preimage "
    "is rejected, and that a second claim or a claim after a refund is rejected. The refund tests mirror those boundaries: "
    "refund at exactly the deadline, after it, before it, by a non-sender, twice, and after a claim. The view tests check "
    "`isClaimable` and `isRefundable` across the state machine and the empty record for an unknown id."
)
body(
    "The ETH suite adds the two cases that only exist for native ETH. The reentrancy test uses `ReentrantReceiver`, whose "
    "`receive()` tries to call `claim` again during the payout. The test asserts that the nested call was attempted and blocked, "
    "that exactly one payout happened, and that the escrow balance is zero. The failed-payout test uses `RejectingRecipient`, "
    "which has no `receive()`; the claim reverts with `EthTransferFailed`, the swap stays `Active`, and the sender can refund "
    "after expiry."
)
body(
    "The coordinator suite runs two escrow handles against the local Hardhat network. It checks the exact step order "
    "(approve, lock MST, lock ETH, claim ETH, claim MST), that every step has a hash, block number and explorer link, that the "
    "assets end with the opposite parties, and that the MST deadline is exactly the margin after the ETH deadline. It also "
    "checks that a too-late ETH lock is refused, that the first lock is verified before the second, that a tampered parameter "
    "is rejected, and that a wrong preimage is refused. The timeout tests use `stopAfterLock` to create two active locks, then "
    "check that a claim after expiry is refused, that a refund before expiry is refused, that a refund after a claim is refused, "
    "that a duplicate claim is refused, and that refunding both legs restores the balances. The observation tests check the "
    "labels from each chain's own clock and the off-chain comparison."
)

h2("2.2 Results")
body(
    "The last run of `npx hardhat test` reports 91 passing tests in about one second. There are no skipped or pending tests. "
    "The tests are deterministic because the fixtures deploy fresh contracts on the in-process Hardhat network and use "
    "`loadFixture` to restore a clean state for each test. Time is advanced with the Hardhat time helpers, so the `T−1`, `T` "
    "and `T+` boundaries are exact rather than approximate."
)
body(
    "The project was also exercised on the real testnets. The MST token used by the demo is at "
    "`0xc32dBCf588DF1Ae3E95139a91672A42e456E79E8` on Ethereum Sepolia. The ERC-20 escrow is at "
    "`0x32b4B2d72EeDf08003bEf203B1C07f6bd48446d2` on Sepolia, and the ETH escrow is at "
    "`0xbf6667fF210417752A7364FF56B8E2B8C3D1c723` on Arbitrum Sepolia. A full swap was completed: approve and lock MST, verify "
    "seven fields, lock ETH, claim ETH, read the revealed preimage and claim MST. The transaction hashes and final states were "
    "checked on both explorers. The timeout refund and the extra leftover-lock recovery were also exercised with testnet funds."
)
body(
    "The browser page was checked in two ways. A stub-DOM harness executed the real `web/app.js` against the real page ids and "
    "the local server, which verified boot, both-chain reads, role switching, button gating, feedback and the recovery button. "
    "The page was also used against the live chains for the manual demo. It was not run through a full browser automation "
    "suite; that is listed as a testing gap."
)

h2("2.3 Testing gaps")
body(
    "There is no fuzz testing, no invariant testing, no mainnet fork, no browser end-to-end automation in CI, no gas benchmark "
    "and no formal verification. The reentrancy test covers the ETH callback; a malicious ERC-20 token is not modelled. The live "
    "testnet run is a manual integration check rather than an automated one. These gaps do not affect the correctness of the "
    "required A/B/C behaviour, but they matter for production confidence and are discussed further in Section 3."
)

page_break()
h1("3. Limitations and discussion")

h2("3.1 Protocol and trust assumptions")
body(
    "The most important limitation is that there is no bridge, oracle, relayer or light client. The two contracts never "
    "communicate; the shared secret is the only link. The coordinator, whether that is the command-line scripts or the user, is "
    "trusted to carry the preimage from one chain to the other and to act before the deadlines. This keeps the contracts small "
    "and avoids a new trusted third party, but it also means the protocol is not fully trustless in the way a light-client "
    "bridge would be."
)
body(
    "The recipient must be online within the margin. If Alice claims the ETH and Bob does not claim the MST before the MST "
    "deadline, Alice can refund the MST after that deadline and ends up with both assets. The contract cannot force Bob to act. "
    "A relayer, a bond or an `anyone can submit the claim and pay the recipient` design would reduce this risk, but each adds "
    "complexity and a new trust assumption. This is a deliberate trade-off, not an oversight."
)
body(
    "The secret must stay secret from Bob until Alice claims the ETH. If Bob learns it early, he can claim the MST first and "
    "then refund his own ETH after the ETH deadline, taking both. The normal UI hides Bob's claim button until the ETH claim "
    "reveals the preimage, but the CLI and demo mode can bypass that ordering because the operator holds the preimage. The "
    "contract itself has no cross-chain check to prevent this; secrecy is the protection."
)
body(
    "The deadlines use each chain's own block timestamp. The margin must therefore be larger than the expected clock skew "
    "between the two chains. The project uses a margin of 600 seconds by default and 60 seconds in the short demo, which is "
    "comfortable for testnets but still an assumption."
)
body(
    "The contracts support full claims and full refunds only. There are no partial fills and no partial refunds. They also do "
    "not support fee-on-transfer or rebasing tokens: the escrow records the requested amount, and a token that delivers less "
    "could break the payout accounting. MST is a normal, fixed ERC-20, so this does not affect the demo, but it is a real "
    "limitation for a general-purpose escrow."
)
body(
    "There is no admin, pause or upgrade function. That is good for predictability and censorship resistance, but it means a "
    "bug cannot be patched. The contracts are unaudited and should only be used with testnet funds."
)

h2("3.2 Operational limitations")
body(
    "The swap ids and preimage live in `.env` and in the browser's `localStorage`. The chain holds the funds, but the client "
    "holds the data needed to act. Losing the ids requires recovering them from events; losing the preimage before a claim "
    "makes the swap impossible to complete and leaves the timeout refund as the only exit. The UI is designed for one browser "
    "holding both roles, not for two separate users on two machines."
)
body(
    "The browser interface is served by a local development server, not a production dApp. It uses MetaMask only, with no "
    "WalletConnect or mobile support, and account switching is explicit rather than automatic. Free RPC endpoints can rate-limit; "
    "the UI keeps the last good snapshot and retries with backoff, and the recovery command can use smaller chunks, but a "
    "dedicated provider is still advisable for a smooth demo."
)
body(
    "The extra leftover-lock scanner is an operational convenience, not a protocol requirement. It scans `Locked` events for "
    "locks whose ids were lost and refunds the expired ones. It is useful after abandoned demo runs, but it is not needed for "
    "the normal flow and is not part of the A/B marking scheme."
)

h2("3.3 Discussion and possible improvements")
body(
    "The design deliberately chooses safety over liveness in the timeout case: if Bob misses his window, Alice can recover her "
    "MST, but Bob loses the ETH. The margin is the main mitigation. A production design could add a relayer or a "
    "permissionless claim-for-recipient function, a bond or penalty, a light-client proof of the other chain, fee-on-transfer "
    "support, WalletConnect, and a proper audit with invariant and fuzz tests. Each of those is a substantial addition, and "
    "none is required for the teaching project."
)
body(
    "Compared with Lab 4, the project removes the `no refund` limitation, separates the single `SimpleHTLC` into two "
    "chain-specific escrows with a shared base, adds 7-field verification, a coordinator, a browser UI and recovery tooling. "
    "The full comparison is in `CHANGES.md` [AI]."
)

page_break()
h1("4. AI assistance and marking")

h2("4.1 Declaration")
body(
    "All source code in this project was developed with AI assistance. The AI assistant was the DeepSeek Harness coding agent "
    "(deepseek-flash model), used throughout the development session. The author supplied the project scope and the Lab 3 / "
    "Lab 4 references, approved the design, reviewed the behaviour and documentation, ran the live MetaMask and testnet steps, "
    "and reported the defects that drove later fixes. The AI generated and edited the Solidity contracts, JavaScript tooling, "
    "browser UI, tests, documentation and presentation material. Third-party libraries such as OpenZeppelin, ethers and Hardhat, "
    "and the already-deployed Lab 3 MST token, are dependencies rather than project code and are not claimed as AI-written."
)
body(
    "No source file was modified to add AI markers, because this report was requested under the instruction not to modify "
    "other files. The marking is therefore centralised in this section: every file and function listed below is AI-assisted "
    "and is tagged [AI]. No code file in the repository is omitted. If an in-file marker is required, the same list can be "
    "applied as a header comment in each file; it was not applied here to respect the instruction."
)

h2("4.2 What the marking means")
body(
    "The tag [AI] means the assistant did at least one of the following: proposed the design, wrote the code, refactored it, "
    "generated tests, diagnosed a failure, or wrote the documentation. It does not mean the AI independently verified a live "
    "transaction. The author executed the MetaMask and testnet steps and observed the results. The tag is shown in dark red "
    "throughout this report so it is easy to find."
)

h2("4.3 AI-assisted contracts")
body(
    "`contracts/HTLCBase.sol` [AI]: the functions `_createSwap`, `claim`, `refund`, `getSwap`, `isClaimable` and `isRefundable`, "
    "plus the `Swap` and `SwapState` types, events and custom errors. The AI designed the state machine, wrote the validation "
    "and checks-effects-interactions logic, added the custom errors and views, and wrote the explanatory comments."
)
body(
    "`contracts/ERC20HTLC.sol` [AI]: the functions `lock`, `_deposit` and `_payout`. The AI wrote the ERC-20 escrow, the "
    "explicit allowance check, the `SafeERC20` deposit and the token payout."
)
body(
    "`contracts/ETHHTLC.sol` [AI]: the functions `lock`, `_deposit` and `_payout`. The AI wrote the payable lock, the "
    "`msg.value` handling, the intentional empty deposit, the low-level `call{value:}` payout and the `EthTransferFailed` check."
)
body(
    "`contracts/mocks/TestMST.sol`, `ReentrantReceiver.sol` and `RejectingRecipient.sol` [AI]: the test token, the reentrant "
    "recipient's `arm`, `claimSwap` and `receive` functions, and the rejecting recipient's `claimSwap`. The AI wrote these as "
    "deterministic test helpers for balances, reentrancy and rejected ETH."
)

h2("4.4 AI-assisted scripts and server")
body(
    "`scripts/lib/config.js` [AI]: `chainConfig`, `amountConfig`, `timelockSeconds`, `timelockMarginSeconds`, `confirmations` "
    "and `swapParamsFromEnv`. The AI wrote the chain and role configuration and the defaults."
)
body(
    "`scripts/lib/chain.js` [AI]: `openProvider`, `connectChain`, `makeChain` and their helpers. The AI wrote the RPC and "
    "chain-id checks, the signer setup, the `NonceManager` wrapping and the contract handles."
)
body(
    "`scripts/lib/tx.js` [AI]: `sendTransaction` and `findEvent`. The AI wrote the confirmation waiting, the transaction "
    "summary and the event parsing."
)
body(
    "`scripts/lib/swapState.js` [AI] and `scripts/lib/artifacts.js` [AI]: the shared decoding/classification re-export and the "
    "artifact/ABI loader. The AI wrote these small support modules so the scripts and the UI use one set of rules and one "
    "artifact source."
)
body(
    "`scripts/lib/protocol.js` [AI]: `executeSwap`, `preflight`, `ensureMstApproval`, `verifyLock`, `observe`, `claimSide`, "
    "`refundSide`, `validActions` and `compareObservations`. The AI designed and wrote the coordinator, the 7-field "
    "verification, the deadline and margin logic, the typed refusals and the two-chain observation."
)
body(
    "`scripts/lib/deploy.js`, `scripts/lib/envFile.js` and `scripts/lib/ui.js` [AI]: `deployHtlc`, `updateEnvFile` and the "
    "console formatting helpers. The AI wrote the deployment, `.env` update and output code."
)
body(
    "`scripts/swap.js`, `status.js`, `claim.js`, `refund.js`, `recover.js`, `deployERC20HTLC.js`, `deployETHHTLC.js`, "
    "`checkConfig.js` and `generateSwapParams.js` [AI]: the `main` function of each command-line tool. The AI wrote the argument parsing, the "
    "coordinator calls and the printed reports."
)
body(
    "`scripts/lib/recover.js` [AI]: `findDeploymentBlock`, `scanLocks` and `recoverLocks`. The AI wrote the extra event-scanning "
    "recovery tool."
)
body(
    "`scripts/serveWeb.js` [AI]: `publicConfig`, `proxyRpc` and the static file handler. The AI wrote the local server, the "
    "public configuration endpoint and the read-only RPC proxy."
)

h2("4.5 AI-assisted browser code and tests")
body(
    "`web/index.html`, `web/app.js` and `web/style.css` [AI]: the page structure, the boot and wallet functions, `refreshWallet`, "
    "`actAs`, `ensureSigner`, `readChain`, `readLeg`, the action functions, the rendering, the demo mode and `recoverHeldMst`. "
    "The AI wrote and iterated the browser interface, including the role and network switching, the feedback banners and the "
    "read-resilience logic."
)
body(
    "`web/htlc-core.js` [AI]: `hashlockFor`, `randomBytes32`, `decodeSwap`, `classify` and the formatting helpers. The AI "
    "wrote the shared rules used by both the browser and the scripts."
)
body(
    "`test/ERC20HTLC.js`, `test/ETHHTLC.js`, `test/CrossChainProtocol.js`, `test/Recover.js`, `test/HtlcCore.js` and `test/helpers.js` [AI]: all "
    "test cases, fixtures and assertions. The AI generated the test suites, the boundary cases, the mock deployments and the "
    "refusal checks."
)
body(
    "`README.md`, `CHANGES.md`, the presentation files and this report [AI]: the user documentation, the Lab 4 change log, the slides and this document. "
    "The AI generated and edited this material; the author reviewed the result."
)
body(
    "`hardhat.config.js` [AI], `package.json` [AI] and `.env.example` [AI]: the build configuration, the npm scripts and the "
    "environment template. The AI wrote or edited these support files as part of the same implementation. Together with the "
    "files listed above, this covers every source, test and configuration file in the repository."
)

h2("4.6 The author's role and the limits of the assistance")
body(
    "The author specified the project scope and the Lab 3 / Lab 4 references, approved the two-chain design and the demo flow, "
    "reviewed the generated behaviour and documentation, ran the live deployment, swap, claim/refund and UI steps in MetaMask, "
    "and reported the real failures that drove the later fixes. Those failures included MetaMask account switching, stale or "
    "rate-limited reads after a claim, the timelock-margin calculation, fee errors and the leftover tokens from abandoned runs. "
    "The author approved the final changes and the presentation."
)
body(
    "The AI did not have a browser with MetaMask and did not independently execute the live transactions; those were performed "
    "by the author. The UI was validated with a stub-DOM harness and HTTP checks against the local server, not with a full "
    "browser automation suite. The live testnet evidence is therefore the author's manual run, supported by the scripts' printed "
    "hashes and the on-chain state. This report itself was also drafted with AI assistance and reviewed by the author."
)

h1("Conclusion")
body(
    "The project turns the Lab 4 single-chain HTLC exercise into a working two-chain swap with a shared state machine, a "
    "timeout refund path, a coordinator that verifies every lock before committing the second asset, and a browser interface "
    "for the demo. It is supported by 91 local tests and a live run on Ethereum Sepolia and Arbitrum Sepolia. Its main "
    "limitation is the off-chain trust model: the two chains are linked only by the secret, and the recipient must claim "
    "within the margin. The design is appropriate for a testnet teaching project, and the report has marked every AI-assisted "
    "file and function so the contribution is transparent."
)

h1("Appendix: verification commands")
body("The following commands were used to verify the project. They are shown in a monospaced font and are not part of the prose.")
for command in (
    "npx hardhat test          # 91 passing",
    "npm run check             # RPC, chain ids, addresses, balances, hashlock",
    "npm run deploy            # deploy both escrows",
    "npm run swap              # full cross-chain swap",
    "npm run status            # independent observation of both legs",
    "npm run refund            # refund after expiry (optionally --wait)",
    "npm run recover           # scan Locked events and refund expired leftovers",
    "npm run ui                # browser UI at http://127.0.0.1:8080",
):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(command)
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    run.font.color.rgb = CODE

doc.core_properties.title = "COMP5521 2026 Project Report"
doc.core_properties.subject = "Cross-chain HTLC swap — MST on Ethereum Sepolia and native ETH on Arbitrum Sepolia"
doc.core_properties.author = "COMP5521 project"

doc.save(DOC)
print("saved", DOC)





