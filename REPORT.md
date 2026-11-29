# COMP5521 2026 Project Report

**Project:** Cross-chain HTLC swap — MST on Ethereum Sepolia ⇄ native ETH on Arbitrum Sepolia
**Scope:** Task A (contracts), Task B (cross-chain scripts) and Task C (browser UI)
**Date:** 29 November 2026

This report describes the implementation, the test evidence, the limitations of the design, and the use of AI assistance. It is a new document; no source file was modified to produce it.

> **AI-assistance marking:** every source file in this project was developed with AI assistance and is marked `[AI]` in Section 4.3. No code file is omitted from that table.

---

## 1. Implementation and key functions

### 1.1 Architecture in one view

The project implements an **atomic cross-chain swap** with two independent HTLC escrows:

- **Ethereum Sepolia:** Alice locks MST (an ERC-20 token) for Bob in `ERC20HTLC`.
- **Arbitrum Sepolia:** Bob locks native ETH for Alice in `ETHHTLC`.
- Both locks store the **same hashlock** `H = keccak256(abi.encodePacked(s))`.
- Alice claims the ETH before its deadline, which publishes `s` in the `Claimed` event.
- Bob uses `s` to claim the MST before its later deadline.
- If a leg is never claimed, the original sender can refund it after that leg's deadline.

The deadlines are ordered so the MST always outlives the ETH by the margin:

```text
T_mst = MST lock time + TIMELOCK_SECONDS + TIMELOCK_MARGIN_SECONDS
T_eth = T_mst - TIMELOCK_MARGIN_SECONDS
```

The two contracts never communicate. The link is the shared secret, carried off-chain by the scripts or the user; this is discussed further in Section 3.

The shared state machine is:

```text
None --lock()--> Active --claim()--> Claimed
                    |
                    +---refund()--> Refunded
```

`Claimed` and `Refunded` are terminal, so a claim and a refund can never both succeed.

### 1.2 Smart contracts

| File | Key functions | Responsibility |
| --- | --- | --- |
| [`contracts/HTLCBase.sol`](contracts/HTLCBase.sol) | `_createSwap`, `claim`, `refund`, `getSwap`, `isClaimable`, `isRefundable` | Shared state machine, storage, validation, events, errors, views, reentrancy guard |
| [`contracts/ERC20HTLC.sol`](contracts/ERC20HTLC.sol) | `lock`, `_deposit`, `_payout` | ERC-20 escrow (MST) on Sepolia; allowance check and `SafeERC20` transfers |
| [`contracts/ETHHTLC.sol`](contracts/ETHHTLC.sol) | `lock`, `_deposit`, `_payout` | Native-ETH escrow on Arbitrum; `msg.value`, `call{value:}` and failure check |
| [`contracts/mocks/`](contracts/mocks) | `ReentrantReceiver`, `RejectingRecipient`, `TestMST` | Test-only helpers for reentrancy, rejected ETH payouts and a controllable ERC-20 |

**`HTLCBase`** is abstract and is never deployed. It provides:

- the `Swap` struct and `SwapState` enum;
- the internal `_swaps` mapping;
- `_createSwap`, which validates the swap id, recipient, amount, hashlock, timelock and duplicate id, writes the swap as `Active`, calls the asset-specific `_deposit`, and emits `Locked`;
- `claim`, which checks existence, `Active` state, recipient, deadline and hashlock, then writes `Claimed`, calls `_payout` and emits `Claimed` with the preimage;
- `refund`, which checks existence, `Active` state, sender and expiry, then writes `Refunded`, calls `_payout` and emits `Refunded`;
- `getSwap`, `isClaimable` and `isRefundable` for off-chain clients.

**`ERC20HTLC.lock`** rejects a zero token address, checks the sender's allowance explicitly (a precise `InsufficientAllowance` error), then calls the shared `_createSwap`. Its `_deposit` pulls the tokens with `safeTransferFrom`; `_payout` sends them with `safeTransfer`.

**`ETHHTLC.lock`** is `payable`, rejects `msg.value == 0`, and records `msg.value` with `token = address(0)`. Its `_deposit` is empty because the ETH arrived with the call; `_payout` uses `call{value:}` and reverts with `EthTransferFailed` if the recipient rejects the ETH. There is no `receive()`/`fallback()`, so plain ETH transfers to the contract revert.

**Security properties implemented:** checks-effects-interactions on claim and refund (state written before the external call), `nonReentrant` on all entry points, `SafeERC20`, explicit custom errors, one-way state transitions, and no admin/upgrade/pause function. A failed ETH payout reverts the whole claim, so the swap remains `Active` and can still be refunded after expiry.

### 1.3 Off-chain coordinator (scripts)

| File | Key functions | Responsibility |
| --- | --- | --- |
| [`scripts/lib/config.js`](scripts/lib/config.js) | `chainConfig`, `amountConfig`, `timelockSeconds`, `timelockMarginSeconds`, `confirmations`, `swapParamsFromEnv` | Chain definitions, role mapping, default amounts/timings, `.env` lookup |
| [`scripts/lib/chain.js`](scripts/lib/chain.js) | `openProvider`, `connectChain`, `makeChain` | RPC connection, chain-id guard, signer/`NonceManager` setup, contract handles |
| [`scripts/lib/tx.js`](scripts/lib/tx.js) | `sendTransaction`, `findEvent` | Send, wait for confirmations, build the hash/block/gas/explorer summary, parse events |
| [`scripts/lib/protocol.js`](scripts/lib/protocol.js) | `executeSwap`, `verifyLock`, `observe`, `claimSide`, `refundSide`, `validActions`, `compareObservations`, `preflight`, `ensureMstApproval` | Chain-agnostic swap orchestration and state checks |
| [`scripts/lib/deploy.js`](scripts/lib/deploy.js) | `deployHtlc` | Deploy one escrow, verify code, write the address to `.env` |
| [`scripts/lib/envFile.js`](scripts/lib/envFile.js) | `updateEnvFile` | Replace only the requested `.env` keys, preserving comments and other keys |
| [`scripts/lib/recover.js`](scripts/lib/recover.js) | `findDeploymentBlock`, `scanLocks`, `recoverLocks` | Extra leftover-lock scanner (see Section 3) |
| [`scripts/swap.js`](scripts/swap.js), [`status.js`](scripts/status.js), [`claim.js`](scripts/claim.js), [`refund.js`](scripts/refund.js), [`deployERC20HTLC.js`](scripts/deployERC20HTLC.js), [`deployETHHTLC.js`](scripts/deployETHHTLC.js), [`recover.js`](scripts/recover.js) | `main` in each file | CLI entry points for deployment, swap, observation, claim, refund and recovery |

**Deployment/configuration.** `openProvider` reads the RPC URL from `.env`, connects, and refuses to continue if the endpoint's chain id differs from the configured one. `deployHtlc` checks the deployer key and gas balance, deploys the compiled artifact, waits for confirmations, verifies `receipt.status == 1` and that code exists at the address, and writes the address to `.env`.

**Successful swap.** [`executeSwap`](scripts/lib/protocol.js) performs:

1. verify the two chain handles are the ERC-20 and ETH escrows on different chains;
2. generate `s` (or accept `--preimage`) and `H = keccak256(s)`;
3. parse amounts and compute `T_mst` and `T_eth = T_mst - margin`;
4. preflight balances and gas;
5. approve MST only if the allowance is short;
6. lock MST as Alice;
7. **verify 7 fields** of the MST lock before Bob commits anything;
8. lock ETH as Bob with `value`;
9. verify 7 fields of the ETH lock;
10. claim ETH as Alice, read the revealed preimage from the `Claimed` event, check it against `H`;
11. claim MST as Bob with that preimage;
12. read both legs again and save `SWAP_PREIMAGE`, `SWAP_HASHLOCK`, `ERC20_SWAP_ID` and `ETH_SWAP_ID` to `.env`.

`verifyLock` reads `getSwap` and compares **state, sender, recipient, token, amount, hashlock and timelock**. Every transaction goes through `sendTransaction`, which waits for `CONFIRMATIONS` blocks and returns the hash, block number, gas and explorer link; `NonceManager` prevents nonce collisions when several transactions are sent in sequence.

**Independent observation.** [`observe`](scripts/lib/protocol.js) takes one snapshot of one chain: its latest block/time, `getSwap`, and labels from `classify` (`claimable`, `refundable`, `expired`, `secondsToExpiry`, ...). `validActions` turns the labels into `claim`, `refund` or `none` with the responsible role. `compareObservations` then compares the two snapshots **off-chain**: identical hashlock, mirrored recipients, both legs created.

**Failure path.** [`claimSide`](scripts/lib/protocol.js) and [`refundSide`](scripts/lib/protocol.js) read the swap and the latest block before sending anything. They refuse missing/expired/claimed/refunded swaps, wrong callers and wrong preimages with a `ProtocolRefusal` (`INVALID_ACTION`). `refund --wait` polls until the deadline passes. `recoverLocks` is an extra utility that scans `Locked` events for locks whose ids were lost and refunds the expired ones; it is not required by the protocol and is discussed in Section 3.

### 1.4 Browser UI (Task C)

| File | Responsibility |
| --- | --- |
| [`web/index.html`](web/index.html) | Single page: secret/amounts, next action, Alice/Bob cards, lock cards, chains, activity |
| [`web/app.js`](web/app.js) | Wallet, role/network switching, reads, actions, feedback, demo mode, recovery button |
| [`web/style.css`](web/style.css) | Styling |
| [`web/htlc-core.js`](web/htlc-core.js) | Hashlock, decoding, classification and formatting shared with the scripts |
| [`scripts/serveWeb.js`](scripts/serveWeb.js) | Local server, public config, read-only RPC proxy |

The page uses MetaMask for writes but reads both chains through the local RPC proxy, so it can show Sepolia and Arbitrum at the same time. The acting account is selected with **Act as Alice / Bob**; the page signs with that address explicitly (`provider.getSigner(address)`), so it can sign as Bob even while MetaMask's own menu shows Alice. Only the acting account's currently valid actions are shown, with detailed result banners (fingerprint comparison, preimage/hashlock, transaction hash, deadline). Demo mode deliberately reveals all actions so an expired or duplicate claim can be demonstrated against the contract. The **Refund held MST** button recovers expired locks created by Alice.

### 1.5 Design rationale

The contract split keeps one auditable state machine (`HTLCBase`) while isolating the only asset-specific operations (`_deposit`, `_payout`, and the different `lock` signatures). The refund path turns the Lab 4 “assets stay locked” limitation into a recoverable timeout path. The timelock margin gives Bob a window after Alice's ETH claim. Coordination is off-chain because the two chains cannot read each other without a bridge, oracle or light client, which would add a different trust assumption.

---

## 2. Tests and results

### 2.1 Test inventory

`npx hardhat test` → **91 passing** on the local Hardhat network.

| Suite | File | Tests | What it covers |
| --- | --- | --- | --- |
| ERC-20 escrow (A1/A3/A4/A5) | [`test/ERC20HTLC.js`](test/ERC20HTLC.js) | 32 | Locking/records/events, duplicate ids, zero fields, allowance, balance, claim payment/event, `T-1`/`T`/after, wrong caller/secret, double claim, claim after refund, refund boundaries, views |
| ETH escrow (A2/A3/A4/A5) | [`test/ETHHTLC.js`](test/ETHHTLC.js) | 30 | `msg.value`, zero value, plain ETH rejection, claim/refund boundaries, re-entrant claim, rejected ETH payout, views |
| Cross-chain coordinator (B) | [`test/CrossChainProtocol.js`](test/CrossChainProtocol.js) | 18 | Full swap, assets moved, margin rule, too-late ETH refusal, 7-field verification, tampered lock, wrong preimage, stop-after-lock, timeout claim/refund, both refunds, duplicate claim, B3 labels/comparison, `.env` writer |
| Leftover recovery (extra) | [`test/Recover.js`](test/Recover.js) | 4 | Deployment-block search, event scan/classification, refund expired only, dry-run |
| Shared rules | [`test/HtlcCore.js`](test/HtlcCore.js) | 7 | Hashlock derivation, malformed preimages, id randomness, swap decoding, boundary classification, formatting |

### 2.2 Test results and evidence

- All **91 tests pass** (`91 passing (1s)` on the last run).
- The contract tests include the critical boundaries: claim succeeds at `T-1` and reverts at exactly `T`; refund succeeds at exactly `T`; a second claim/refund and a claim-after-refund/refund-after-claim revert with `SwapNotActive`.
- The ETH tests include `ReentrantReceiver` (nested claim blocked, one payout only) and `RejectingRecipient` (failed payout reverts the claim and leaves the swap refundable).
- The B tests drive the real `protocol.js` functions against two local escrow handles; they verify the 7 fields, the `T_mst - T_eth = margin` rule, the refusal of a too-late ETH lock, the full claim flow, and both refund paths.
- The `.env` writer test proves that unrelated keys and comments survive an update.

**Live testnet evidence.** Both escrows were deployed and a full swap completed on the real testnets:

| Contract | Network | Address |
| --- | --- | --- |
| MST (Lab 3 token) | Ethereum Sepolia | `0xc32dBCf588DF1Ae3E95139a91672A42e456E79E8` |
| `ERC20HTLC` | Ethereum Sepolia | `0x32b4B2d72EeDf08003bEf203B1C07f6bd48446d2` |
| `ETHHTLC` | Arbitrum Sepolia | `0xbf6667fF210417752A7364FF56B8E2B8C3D1c723` |

The live run covered deploy → lock MST → verify → lock ETH → claim ETH → claim MST; timeout refunds and the extra leftover scanner were also exercised with testnet funds. The UI was smoke-tested with a stub DOM built from `index.html` and against the live chains; it was not run through a full browser automation suite.

### 2.3 What is not tested

There is no fuzz testing, invariant testing, mainnet fork, browser end-to-end automation in CI, gas benchmark or formal verification. The reentrancy test covers the ETH callback; a malicious ERC-20 token is not modelled. The 91 tests are deterministic local tests; the live testnet run is a manual integration check.

---

## 3. Limitations and discussion

### 3.1 Protocol and trust model

- **No bridge, oracle, relayer or light client.** The two escrows never communicate; the shared secret is the only link. The coordinator (the scripts or the user) is trusted to carry the preimage and act in time.
- **The recipient must be online within the margin.** If Alice claims the ETH and Bob does not claim the MST before `T_mst`, Alice can refund the MST after expiry and ends with both assets. The contract cannot force Bob to claim. A relayer or an “anyone may submit the claim and pay the recipient” design would reduce this risk.
- **The preimage must stay secret from Bob until Alice claims.** If Bob learns `s` early, he can claim the MST first and then refund his own ETH after `T_eth`, taking both. The normal UI hides Bob's claim until the ETH claim reveals `s`; the CLI and demo mode can bypass that ordering because the operator holds the preimage.
- **Clock-skew assumption.** Each deadline uses its own chain's block timestamp; the margin must be larger than expected skew.
- **Full claim/refund only.** No partial fills or partial refunds.
- **Fee-on-transfer and rebasing tokens are not supported.** The escrow records the requested amount; a token that delivers less can break the payout accounting.
- **No admin, pause or upgrade.** A bug cannot be patched; this is a testnet demo, not a production system.
- **The contracts are unaudited.** They should not hold real funds.

### 3.2 Client and operational limitations

- **State lives in `.env` and `localStorage`.** Losing the swap ids or preimage requires recovery from events or the published claim. The UI is designed for one browser holding both roles.
- **Local dev server only.** `scripts/serveWeb.js` is a local server and read-only RPC proxy; it is not a production dApp deployment.
- **Free RPC endpoints rate-limit.** The UI keeps the last good snapshot and retries with backoff; the CLI supports `--chunk`/`--from-block`; a dedicated provider is still advisable.
- **MetaMask only.** No WalletConnect or mobile support; account switching is explicit.

### 3.3 Testing and assurance gaps

No fuzz/invariant tests, no mainnet fork, no browser E2E in CI, no gas benchmarks and no formal verification. The leftover scanner and the UI recovery button are extra operational tools, not required protocol features; they are tested separately (4 tests) but not part of the core A/B flow.

### 3.4 Discussion and possible improvements

The design deliberately keeps the contracts small and independent: one state machine, two thin asset adapters, no cross-chain state on-chain. The refund path and the margin are the safety net. The main trade-off is **liveness versus safety**: if Bob misses his window, the protocol prefers Alice's ability to refund the MST over Bob's ability to claim late. A production design could add a relayer/anyone-can-claim-for-recipient mechanism, a bond or penalty, a light-client proof, fee-on-transfer support, WalletConnect, and a proper audit plus invariant tests.

Compared with the Lab 4 teaching example, the project removes Lab 4's biggest limitation (no refund), separates the single `SimpleHTLC` into two chain-specific escrows with a shared base, and adds verification, a coordinator, a UI and recovery tooling. The full comparison is in [CHANGES.md](CHANGES.md).

---

## 4. AI assistance: declaration and marking

### 4.1 Declaration

**All source code in this project was developed with AI assistance.** The AI assistant was the **DeepSeek Harness coding agent (deepseek-flash model)**, used through the development session. The author supplied the requirements and the Lab 3 / Lab 4 context, reviewed the outputs, ran the live testnet transactions, and reported defects; the AI generated and edited the Solidity contracts, JavaScript tooling, browser UI, tests, documentation and presentation material.

No source file was modified to add AI markers, because this report was requested under the instruction “do not modify other files”. The marking is therefore centralised in this section: **every file and function listed in Table 4.1 is `[AI]` (AI-assisted)**, and no code file in the repository is omitted from that table. If the course requires an in-file marker, the same list can be applied as a header comment in each file; it was not applied here to respect that instruction.

### 4.2 What “AI-assisted” covers

`[AI]` means the assistant did at least one of: proposed the design, wrote the code, refactored it, generated tests, diagnosed a failure, or wrote the documentation. It does **not** mean the AI independently verified a live transaction: the author executed the MetaMask and testnet steps and observed the results.

### 4.3 Marking table

**Table 4.1 — AI-assisted files, functions and assistance.**

| `[AI]` File | Functions / modules | Assistance provided |
| --- | --- | --- |
| `contracts/HTLCBase.sol` | `_createSwap`, `claim`, `refund`, `getSwap`, `isClaimable`, `isRefundable`, events/errors | Designed the state machine and validation; wrote the Solidity, comments, custom errors, CEI checks and views |
| `contracts/ERC20HTLC.sol` | `lock`, `_deposit`, `_payout` | Wrote the ERC-20 escrow, allowance check, `SafeERC20` deposit/payout |
| `contracts/ETHHTLC.sol` | `lock`, `_deposit`, `_payout` | Wrote the payable escrow, `msg.value` handling, `call{value:}` and failure check |
| `contracts/mocks/TestMST.sol`, `ReentrantReceiver.sol`, `RejectingRecipient.sol` | test token, `arm`/`claimSwap`/`receive`, `claimSwap` | Wrote the test-only helpers for balances, reentrancy and rejected ETH |
| `scripts/lib/config.js` | `chainConfig`, `amountConfig`, `timelockSeconds`, `timelockMarginSeconds`, `confirmations`, `swapParamsFromEnv` | Wrote chain/role config and defaults |
| `scripts/lib/chain.js` | `openProvider`, `connectChain`, `makeChain` and helpers | Wrote RPC/chain-id checks, signer setup, `NonceManager`, contract handles |
| `scripts/lib/tx.js` | `sendTransaction`, `findEvent` | Wrote confirmation waiting, summaries and event parsing |
| `scripts/lib/protocol.js` | `executeSwap`, `preflight`, `ensureMstApproval`, `verifyLock`, `observe`, `claimSide`, `refundSide`, `validActions`, `compareObservations` | Designed and wrote the coordinator, 7-field verification, deadline logic, refusals and observations |
| `scripts/lib/deploy.js`, `scripts/lib/envFile.js`, `scripts/lib/ui.js` | `deployHtlc`, `updateEnvFile`, output helpers | Wrote deployment, `.env` updates and console formatting |
| `scripts/swap.js`, `status.js`, `claim.js`, `refund.js`, `recover.js`, `deployERC20HTLC.js`, `deployETHHTLC.js`, `generateSwapParams.js` | `main` in each CLI | Wrote the command-line wrappers, argument parsing and reports |
| `scripts/lib/recover.js` | `findDeploymentBlock`, `scanLocks`, `recoverLocks` | Wrote the extra event-scanning recovery tool |
| `scripts/serveWeb.js` | `publicConfig`, `proxyRpc`, static handler | Wrote the local server, public config and RPC proxy |
| `web/htlc-core.js` | `hashlockFor`, `randomBytes32`, `decodeSwap`, `classify`, formatting | Wrote the shared rules used by both CLI and UI |
| `web/index.html`, `web/app.js`, `web/style.css` | boot, `refreshWallet`, `actAs`, `ensureSigner`, `readChain`, `readLeg`, actions, rendering, demo mode, `recoverHeldMst` | Wrote and iterated the browser UI, role/network switching, feedback and recovery |
| `test/ERC20HTLC.js`, `test/ETHHTLC.js`, `test/CrossChainProtocol.js`, `test/Recover.js`, `test/HtlcCore.js` | all test cases and fixtures | Generated the test suites, boundary cases, mocks and assertions |
| `README.md`, `CHANGES.md`, `presentation/` | documentation and slides | Generated/edited the documentation and presentation material |

### 4.4 What the author did

The author:

- specified the project scope and the Lab 3 / Lab 4 references;
- approved the two-chain design and the demo flow;
- reviewed the generated behaviour, outputs and documentation;
- ran the live deployment, swap, claim/refund and UI steps in MetaMask;
- reported real failures that drove fixes: MetaMask account switching, stale/rate-limited reads after a claim, the timelock-margin calculation, fee errors, and the leftover tokens from abandoned runs;
- approved the changes and the final presentation.

This report itself was also drafted with AI assistance and reviewed by the author.

### 4.5 Limits of the AI assistance

The AI did not have a browser with MetaMask and did not independently execute the live transactions; those were performed by the author. The UI was validated with a stub-DOM harness and HTTP checks against the local server, not with a full browser automation suite. The live testnet evidence in Section 2.2 is therefore the author's manual run, supported by the scripts' printed hashes and the on-chain state.

---

## Appendix: verification commands

```bash
npx hardhat test        # 91 passing
npm run check           # RPC, chain ids, addresses, balances, hashlock
npm run deploy          # deploy both escrows
npm run swap            # full cross-chain swap
npm run status          # independent observation of both legs
npm run refund          # refund after expiry (optionally --wait)
npm run recover         # scan Locked events and refund expired leftovers
npm run ui              # browser UI at http://127.0.0.1:8080
```
