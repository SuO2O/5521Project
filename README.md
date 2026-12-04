# COMP5521 2026: Cross-Chain HTLC Swap

A two-chain atomic swap between **MST on Ethereum Sepolia** and **native ETH on Arbitrum Sepolia**. Alice locks MST for Bob, Bob locks ETH for Alice, Alice claims the ETH to reveal the secret, and Bob uses that secret to claim the MST. If a lock is never claimed, its original sender can refund it after the deadline.

The project covers all three tasks:

| Task | Deliverable | Status |
| --- | --- | --- |
| A | `ERC20HTLC` (MST on Sepolia) and `ETHHTLC` (ETH on Arbitrum Sepolia), sharing `HTLCBase` | Implemented |
| B | Deployment/configuration, swap coordinator, independent observation and timeout recovery | Implemented |
| C | Single-page MetaMask UI served by a local Node.js server | Implemented |

See [CHANGES.md](CHANGES.md) for the differences from Lab 4, and [REPORT.docx](REPORT.docx) for the project report.

---

## 1. Installation

### Prerequisites

- **Node.js 20 LTS** (or another current LTS) and npm.
- **MetaMask** in a desktop browser.
- Two **disposable testnet accounts** (Alice and Bob) with a little Sepolia ETH.
- Alice needs **Sepolia MST** for the swap and Sepolia ETH for gas.
- Bob needs **Arbitrum Sepolia ETH** for the 0.001 ETH lock plus gas, and Sepolia ETH for the MST claim gas.
- An RPC endpoint for each chain (Infura, Alchemy or another provider).

> Use testnet funds only. Never commit `.env`, and never use mainnet private keys.

### Install the dependencies

From the project root:

```bash
npm install
```

### Create `.env`

The repository contains a template:

```bash
# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Fill in the RPC URLs, the two private keys and addresses, and the Lab 3 MST address. The full list is in Section 2. A minimal `.env` for a fresh deployment looks like this:

```env
SEPOLIA_RPC_URL=https://sepolia.infura.io/v3/YOUR_PROJECT_ID
ARBITRUM_SEPOLIA_RPC_URL=https://arbitrum-sepolia.infura.io/v3/YOUR_PROJECT_ID

ALICE_PRIVATE_KEY=0x...
BOB_PRIVATE_KEY=0x...
ALICE_ADDRESS=0x...
BOB_ADDRESS=0x...

MST_ADDRESS=0x...

# Filled in by the deployment scripts
SEPOLIA_ERC20_HTLC_ADDRESS=
ARBITRUM_ETH_HTLC_ADDRESS=

# Optional demo defaults (these are also the code defaults)
ERC20_AMOUNT=1
ETH_AMOUNT=0.001
TIMELOCK_SECONDS=3600
TIMELOCK_MARGIN_SECONDS=600
CONFIRMATIONS=1
```

`ALICE_ADDRESS` and `BOB_ADDRESS` must be the addresses derived from the two private keys; the scripts check this and refuse to sign if they disagree.

### Compile

```bash
npm run compile
# or
npx hardhat compile
```

> On Windows, if PowerShell blocks `npx.ps1`, use `npx.cmd` instead.

---

## 2. Network configuration

The two legs deliberately live on two chains:

| Role | Network | Chain ID | RPC variable | Explorer |
| --- | --- | --- | --- | --- |
| MST escrow (`ERC20HTLC`) | Ethereum Sepolia | `11155111` | `SEPOLIA_RPC_URL` | <https://sepolia.etherscan.io> |
| ETH escrow (`ETHHTLC`) | Arbitrum Sepolia | `421614` | `ARBITRUM_SEPOLIA_RPC_URL` | <https://sepolia.arbiscan.io> |

The roles are fixed in `scripts/lib/config.js`:

| Actor | Sends | Receives |
| --- | --- | --- |
| **Alice** | MST on Sepolia | ETH on Arbitrum Sepolia |
| **Bob** | ETH on Arbitrum Sepolia | MST on Sepolia |

`hardhat.config.js` exposes the networks as `sepolia` and `arbitrumSepolia`; the task scripts also accept the aliases `eth`, `ethereum`, `arb` and `arbitrum`.

### `.env` reference

| Variable | Required | Meaning |
| --- | --- | --- |
| `SEPOLIA_RPC_URL` | yes | Ethereum Sepolia RPC endpoint |
| `ARBITRUM_SEPOLIA_RPC_URL` | yes | Arbitrum Sepolia RPC endpoint |
| `ALICE_PRIVATE_KEY` | yes | Alice's signing key (testnet only) |
| `BOB_PRIVATE_KEY` | yes | Bob's signing key (testnet only) |
| `ALICE_ADDRESS`, `BOB_ADDRESS` | yes | Must match the keys above |
| `MST_ADDRESS` | yes | Lab 3 `MySimpleToken` on Sepolia |
| `SEPOLIA_ERC20_HTLC_ADDRESS` | after deploy | Written by `npm run deploy:sepolia` |
| `ARBITRUM_ETH_HTLC_ADDRESS` | after deploy | Written by `npm run deploy:arbitrum` |
| `SWAP_PREIMAGE`, `SWAP_HASHLOCK` | after `swap`/`params` | Secret and its hash |
| `ERC20_SWAP_ID`, `ETH_SWAP_ID` | after `swap` | The two independent swap ids |
| `ERC20_AMOUNT`, `ETH_AMOUNT` | optional | Demo amounts; defaults `1` and `0.001` |
| `TIMELOCK_SECONDS` | optional | Base timelock; default `3600` |
| `TIMELOCK_MARGIN_SECONDS` | optional | How much later the MST expires than the ETH; default `600` |
| `CONFIRMATIONS` | optional | Blocks to wait per transaction; default `1` |
| `ETHERSCAN_API_KEY` | optional | Only for source verification |

Every RPC call is checked against the expected chain id before a transaction is sent, so a mis-pointed RPC cannot deploy to the wrong network. The `.env` file is git-ignored.

### MetaMask

- Import both test accounts into MetaMask.
- The UI can add the two testnets with its **Switch to Sepolia** / **Switch to Arbitrum** buttons if MetaMask does not have them yet.
- The page signs with an explicit account address, so both accounts must be **connected/authorised** once. On the first **Connect**, tick both accounts in the MetaMask popup. After that, the **Act as Alice / Bob** buttons switch the signing account without changing MetaMask's own account menu.
- Use **one browser** for both roles: the preimage and swap ids are kept in that browser's `localStorage`.

---

## 3. Deployment

### Deploy both escrows

```bash
# one command for both chains
npm run deploy

# or separately
npm run deploy:sepolia
npm run deploy:arbitrum
```

Each deployment script:

1. reads the RPC URL and checks the chain id;
2. checks the deployer's gas balance;
3. deploys `ERC20HTLC` or `ETHHTLC`;
4. waits for confirmations and checks `receipt.status`;
5. checks that code exists at the new address;
6. writes the address to `.env`.

Useful options: `--account bob` (default `alice`), `--confirmations 2`, and `--no-save-env` (print the address instead of writing `.env`).

### Verify the configuration

After deployment:

```bash
npm run check
```

This checks both RPC endpoints, both chain ids, the HTLC and MST code, the participant addresses and balances, the amount/timelock settings, and that `SWAP_PREIMAGE` still hashes to `SWAP_HASHLOCK`.

### Verify the source on the explorers (optional)

Both contracts have no constructor arguments:

```bash
npx hardhat verify --network sepolia <SEPOLIA_ERC20_HTLC_ADDRESS>
npx hardhat verify --network arbitrumSepolia <ARBITRUM_ETH_HTLC_ADDRESS>
```

### Current live demo addresses

These are the addresses used for the recorded demo. Re-running the deployment scripts updates `.env` with new addresses.

| Contract | Network | Address | Explorer |
| --- | --- | --- | --- |
| MST token (Lab 3) | Ethereum Sepolia | `0xc32dBCf588DF1AeE3E95139a91672A42e456E79E8` | <https://sepolia.etherscan.io/address/0xc32dBCf588DF1AeE3E95139a91672A42e456E79E8> |
| `ERC20HTLC` | Ethereum Sepolia | `0x32b4B2d72EeDf08003bEf203B1C07f6bd48446d2` | <https://sepolia.etherscan.io/address/0x32b4B2d72EeDf08003bEf203B1C07f6bd48446d2> |
| `ETHHTLC` | Arbitrum Sepolia | `0xbf6667fF210417752A7364FF56B8E2B8C3D1c723` | <https://sepolia.arbiscan.io/address/0xbf6667fF210417752A7364FF56B8E2B8C3D1c723> |

---

## 4. Frontend launch

```bash
npm run ui
```

Open <http://127.0.0.1:8080>. The page is plain HTML/CSS/JavaScript with no build step. It reads both chains through the local server's read-only RPC proxy, so the browser never receives the RPC API key and can display Sepolia and Arbitrum at the same time.

To use another port:

```bash
# macOS / Linux
WEB_PORT=8081 npm run ui

# Windows PowerShell
$env:WEB_PORT=8081; npm run ui
```

The server reads `.env` at startup. **Restart `npm run ui` after changing `.env` or redeploying.** The page itself does not need a rebuild; refresh the browser after `.env` changes.

### Page sections

1. **Secret and amounts** — preimage/hashlock, swap ids, amounts, timelock and margin. **Generate new secret** creates a fresh swap.
2. **Next action** — what the selected actor should do next.
3. **Alice and Bob** — actor cards; **Act as** switches the signing account; the **Show every action (demo)** toggle reveals all actions.
4. **Locks** — state, amount, deadline, 7-field verification result, contract link.
5. **Chains** — block, base fee, escrow holdings, read/retry status, and the **Refund held MST** recovery button.
6. **Activity** — transaction hashes, explorer links and decoded contract errors.

A normal swap uses the acting account's buttons only: Alice sees **Approve MST**, **Lock MST**, **Claim ETH** and **Refund MST** when valid; Bob sees **Verify Alice's lock**, **Lock ETH**, **Claim MST** and **Refund ETH** when valid. The counterparty's buttons appear after **Act as**.

---

## 5. Reproducible live demonstration

### 6.1 Before the demo

- `.env` is filled in and both escrows are deployed; `npm run check` passes.
- Both MetaMask accounts are imported and funded; both are authorised once (Connect → tick both).
- One browser is used for both roles.
- Open <http://127.0.0.1:8080> and press **Connect**; the header should show an acting account and a network.
- Press **Reset** on the page before starting a new scenario, then set the amounts and timings below and press **Generate new secret**.

> The examples use small values (1 MST / 0.001 ETH) so the demo is cheap. The default timelock is 3600 s; the success demo uses 300 s so it fits a short presentation. The refund demo uses 120 s.

### 6.2 Successful swap — UI

Set **MST 1**, **ETH 0.001**, **timelock 300**, **margin 120**, then **Generate new secret**. This gives the MST a deadline of lock time + 420 s and the ETH a deadline of lock time + 300 s.

| # | Actor / network | Action | Expected result |
| --- | --- | --- | --- |
| 1 | Alice · Sepolia | **Approve MST** | Approval confirmed; the escrow can pull 1 MST |
| 2 | Alice · Sepolia | **Lock MST** | MST badge `Active`; 7/7 fields verified; countdown starts at about 7 min |
| 3 | Bob · switch to Arbitrum | **Act as Bob**, **Switch to Arbitrum**, **Verify Alice's lock** | Fingerprints match; the page shows “Alice's lock is valid” |
| 4 | Bob · Arbitrum | **Lock ETH** | ETH badge `Active`; deadline is exactly `T_mst − 120 s` |
| 5 | Alice · Arbitrum | **Act as Alice** (stays on Arbitrum), **Claim ETH** | ETH `Claimed`; the preimage becomes public in the `Claimed` event |
| 6 | Bob · Sepolia | **Act as Bob**, **Switch to Sepolia**, **Claim MST** | MST `Claimed`; Bob receives 1 MST |
| 7 | — | Check **Locks** and **Chains** | Both legs `Claimed`; escrow MST 0; escrow ETH 0 |

Expected final balances: Alice has the 0.001 ETH (minus gas), Bob has the 1 MST, and neither escrow holds anything. Open one transaction from each chain in the activity log to show the two explorers.

### 6.3 Successful Swap

The one-command version performs the whole sequence (approve if needed, lock MST, verify, lock ETH, claim ETH, claim MST) and writes the four swap values to `.env`:

```bash
npm run check
npm run swap -- --mst-amount 1 --eth-amount 0.001 --timelock 300 --margin 120
npm run status
```

`swap` prints every transaction hash, block number and explorer link. `status` should show both legs `Claimed`.

For a step-by-step CLI demonstration, stop after the locks and claim the two legs separately:

```bash
npm run swap -- --mst-amount 1 --eth-amount 0.001 --timelock 300 --margin 120 --stop-after-lock
npm run status
npm run claim -- --chain arbitrum    # Alice claims the ETH; the preimage becomes public
npm run claim -- --chain sepolia     # Bob claims the MST with the same preimage
npm run status
```

### 6.4 Refund scenario — UI

Set **MST 1**, **ETH 0.001**, **timelock 120**, **margin 60**, then **Generate new secret**. The ETH expires at lock time + 120 s and the MST at lock time + 180 s.

> Work quickly: Bob must lock the ETH before its 120 s deadline. If it expires before he locks, press **Reset** and repeat with timelock 180 and margin 90.

| # | Actor / network | Action | Expected result |
| --- | --- | --- | --- |
| 1 | Alice · Sepolia | **Approve MST**, then **Lock MST** | MST `Active`; countdown starts at about 3 min |
| 2 | Bob · Arbitrum | **Act as Bob**, **Switch to Arbitrum**, **Verify Alice's lock**, then **Lock ETH** | ETH `Active`; countdown starts at about 2 min |
| 3 | — | **Do not claim** | Both locks stay `Active` |
| 4 | — | Before expiry | No **Refund** button is offered. Optionally run `npm run refund`: it refuses with “still claimable …, refund unlocks at …” |
| 5 | — | Wait until both countdowns read “expired … ago” | At least 3 minutes after the MST lock |
| 6 | Bob · Arbitrum | **Refund ETH** | ETH `Refunded`; Bob's 0.001 ETH returns |
| 7 | Alice · Sepolia | **Act as Alice**, **Switch to Sepolia**, **Refund MST** | MST `Refunded`; Alice's 1 MST returns |
| 8 | — | Check **Locks** and **Chains** | Both legs `Refunded`; escrow ETH 0; escrow MST 0 |

The two legs are independent: if only one is expired, refund that one and leave the other for later. A refund is only accepted from the original sender and only at or after that leg's deadline.

### 6.5 Refund Scenario

```bash
npm run swap -- --mst-amount 1 --eth-amount 0.001 --timelock 120 --margin 60 --stop-after-lock
npm run status

# Before expiry: refused, no transaction is sent
npm run refund

# Wait until both deadlines pass, then:
npm run claim -- --chain arbitrum    # refused: expired, only refund is valid now
npm run refund                       # refunds both legs, each signed by its sender
npm run status                       # both legs Refunded
```

`npm run refund -- --wait --wait-timeout 600` will poll until the legs are refundable instead of failing immediately. Each leg is refunded by its original sender: MST by Alice, ETH by Bob.

### 6.6 Optional negative checks

Tick **Show every action (demo)** on the page to reveal all buttons, then:

- after a successful claim, click the same **Claim** again → the contract reverts with `SwapNotActive` and no tokens move;
- after expiry, click **Claim** → `SwapExpired`;
- before expiry, click **Refund** → `SwapNotExpired`.

These attempts are sent to the contract, so the reverted transaction costs gas; the CLI, by contrast, pre-checks and refuses before signing. The detail is in the activity log.

### 6.7 Optional: recovering a forgotten lock

If a demo was abandoned and the swap ids were lost, the extra recovery tool finds the escrow's `Locked` events and refunds the expired locks:

```bash
npm run recover                    # report only
npm run recover -- --execute       # refund the expired locks
npm run recover -- --chain sepolia --execute
```

The page's **Refund held MST** button does the same for expired MST locks created by Alice. This is an operational extra, not part of the required A/B/C flow.

---

## 6. How it works

Each escrow is a small state machine:

```text
None --lock()--> Active --claim()--> Claimed
                    |
                    +---refund()--> Refunded
```

`claim` is valid only by the recipient, only before the deadline, and only with the exact preimage; `refund` is valid only by the original sender, only at/after the deadline. A swap leaves `Active` exactly once, so claim and refund cannot both succeed.

The deadlines are ordered:

```text
T_mst = MST lock time + TIMELOCK_SECONDS + TIMELOCK_MARGIN_SECONDS
T_eth = T_mst - TIMELOCK_MARGIN_SECONDS
```

The MST therefore always expires exactly the margin after the ETH, so Bob has time to claim the MST after Alice claims the ETH and reveals the secret. The two contracts never communicate; the shared secret is the only link, and the scripts carry it off-chain.

The contracts are in `contracts/HTLCBase.sol` (shared state machine), `contracts/ERC20HTLC.sol` (MST) and `contracts/ETHHTLC.sol` (ETH). The coordinator is in `scripts/lib/protocol.js`; the UI is in `web/`. The full design is in [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

---

## 7. Command reference

| Command | What it does |
| --- | --- |
| `npm run compile` | Compile the Solidity contracts |
| `npm run params` | Print a fresh preimage, hashlock and two swap ids without deploying |
| `npm run check` | Check RPC, chain ids, addresses, balances and the stored hashlock |
| `npm run deploy` | Deploy both escrows |
| `npm run deploy:sepolia` | Deploy `ERC20HTLC` |
| `npm run deploy:arbitrum` | Deploy `ETHHTLC` |
| `npm run swap` | Run the full swap (`--stop-after-lock` to stop after the locks) |
| `npm run status` | Read both legs independently (`--json`, `--no-balances`) |
| `npm run claim` | Claim a leg (`--chain`, `--preimage`, `--erc20-swap-id`, `--eth-swap-id`) |
| `npm run refund` | Refund expired legs (`--chain`, `--wait`, `--wait-timeout`) |
| `npm run recover` | Scan `Locked` events and refund expired leftovers (`--execute`) |
| `npm run ui` | Serve the browser UI at `http://127.0.0.1:8080` |

---

## 8. Project layout

```text
contracts/
  HTLCBase.sol          shared state machine, validation, events, errors, views
  ERC20HTLC.sol         MST escrow on Sepolia
  ETHHTLC.sol           native-ETH escrow on Arbitrum Sepolia
scripts/
  lib/config.js         chains, roles, defaults, aliases
  lib/chain.js          provider, chain-id guard, signers, NonceManager
  lib/tx.js             send, wait for confirmations, parse events
  lib/protocol.js       executeSwap, verifyLock, observe, claimSide, refundSide
  lib/deploy.js         deploy one escrow and write .env
  lib/envFile.js        safe .env updates
  lib/recover.js        extra leftover-lock scanner
  swap.js, status.js, claim.js, refund.js, recover.js, deploy*.js, checkConfig.js
  serveWeb.js           local UI server and read-only RPC proxy
web/
  index.html, app.js, style.css, htlc-core.js
```

---

## 9. Troubleshooting

**`npx` is blocked by PowerShell.** Use `npx.cmd`, for example `npx.cmd hardhat compile`.

**Wrong account or network.** The page shows only the acting account's valid actions. Use **Act as Alice / Bob** and the header network buttons. If an action is disabled, its tooltip and the **Next action** line say what is needed.

**MetaMask does not switch accounts when I press “Act as”.** The page signs with an explicit address, so the selected actor is used even if MetaMask's menu still shows the other account. If the account is not authorised, MetaMask asks once; tick that account too.

**“max fee per gas less than block base fee”.** The page computes EIP-1559 fees from the target chain and retries once with doubled fees. If it persists, MetaMask is using a manual gas setting; set it to Market/site suggested.

**“Cannot read …” / “retrying” on the Chains card.** The RPC provider is busy or rate-limiting (often HTTP 429). The page keeps the last good snapshot and retries with backoff. Wait, press **Refresh state**, or use another RPC URL in `.env`. The CLI can use `npm run recover -- --chunk 2000 --from-block ...`.

**“nonce has already been used”.** Wait for the previous transaction to settle and retry; the scripts use a `NonceManager`, but an interrupted run can still leave a gap.

**A contract error.** The activity log shows the custom error: `SwapExpired` (claim after the deadline), `SwapNotExpired` (refund before it), `SwapNotActive` (already claimed/refunded), `NotSender` / `NotRecipient`, `InvalidPreimage`, `EthTransferFailed`. The CLI also prints these and refuses before sending when it can.

**Lost swap ids or preimage.** The ids can be recovered from `Locked` events with `npm run recover`; a published preimage is in the `Claimed` event. The page's **Refund held MST** is the UI shortcut for Alice's expired MST locks.

**Port 8080 is in use.** Run `WEB_PORT=8081 npm run ui` (`$env:WEB_PORT=8081; npm run ui` in PowerShell).

**The page has no data after changing `.env`.** Restart `npm run ui`; the server reads `.env` at startup.

---

## 10. Limitations and further reading

The main limitation is the off-chain trust model: the two chains are linked only by the secret, so the coordinator or user must act in time. If Alice claims the ETH and Bob misses the MST deadline, Alice can end up with both assets. The contracts are testnet-only and unaudited; fee-on-transfer tokens, partial fills and production key management are out of scope.


