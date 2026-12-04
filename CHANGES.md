# Changes from the Lab 4 teaching example

This project keeps the Lab 4 HTLC idea — one secret, two locks, claim with the preimage — but turns the single-chain classroom demo into a two-chain swap. The Lab 4 code is **not modified**; this is a separate implementation that uses the Lab 3 MST token on Ethereum Sepolia and native ETH on Arbitrum Sepolia.

Lab 4 reference: `Lab4-COMP5521-2026/contracts/SimpleHTLC.sol` — one contract on Sepolia, two asset paths, `claim` only, **no refund**, no cross-chain coordination and no UI.

## At a glance

| Area | Lab 4 teaching example | This project |
| --- | --- | --- |
| Chains | One chain (Sepolia) | Two chains: Sepolia + Arbitrum Sepolia |
| Contracts | One `SimpleHTLC` for both assets | `ERC20HTLC` and `ETHHTLC`, sharing `HTLCBase` |
| Asset model | `AssetType` enum inside one contract | Separate escrows with `_deposit` / `_payout` hooks |
| Lifecycle | `bool claimed` | `None → Active → Claimed \| Refunded` state machine |
| Refund | **Not implemented** (assets stay locked) | `refund()` after expiry, sender only |
| Timelocks | One deadline per lock | Ordered: MST outlives ETH by a margin |
| Views | Public `swaps` mapping | `getSwap`, `isClaimable`, `isRefundable` |
| Errors | Generic `InvalidInput` | One custom error per failure |
| Token transfer | Direct `transfer` / `transferFrom` | OpenZeppelin `SafeERC20` |
| Coordination | Manual scripts, copy-paste `.env` | B1–B4 commands, `.env` writer, verification |
| UI | None | Task C browser UI with MetaMask |
| Tests | One teaching test file | 91 tests across contracts, protocol, UI rules and recovery |

## 1. Contract differences

### Two contracts instead of one

Lab 4 uses one `SimpleHTLC` with `createERC20Swap` and `createETHSwap`. This project splits the shared logic into [`HTLCBase.sol`](contracts/HTLCBase.sol) and two concrete escrows:

- [`ERC20HTLC.sol`](contracts/ERC20HTLC.sol) — MST on Ethereum Sepolia;
- [`ETHHTLC.sol`](contracts/ETHHTLC.sol) — native ETH on Arbitrum Sepolia.

The shared base contains the state machine, storage, validation, events, errors, views and `claim`/`refund`. The concrete contracts only implement the asset boundary:

- `lock` (different signature: token/amount vs `msg.value`);
- `_deposit` (`safeTransferFrom` vs empty, because ETH already arrived);
- `_payout` (`safeTransfer` vs `call{value:}` + failure check).

This removes the `AssetType` branch from the critical claim path and keeps one auditable state machine.

### Refund and a real state machine

Lab 4 explicitly has **no refund**: if a lock expires, the asset remains stuck. This project adds:

- `None → Active → Claimed | Refunded` ([`HTLCBase.sol`](contracts/HTLCBase.sol));
- `refund(swapId)`, callable only by the original sender, only when `block.timestamp >= timelock`;
- terminal states, so claim and refund can never both succeed;
- `isClaimable` / `isRefundable` views.

### Stronger validation and diagnostics

Compared with Lab 4:

- each failure has its own custom error (`InvalidSwapId`, `InvalidRecipient`, `InvalidToken`, `InvalidAmount`, `InvalidHashlock`, `InvalidTimelock`, `InsufficientAllowance`, `SwapAlreadyExists`, `SwapNotFound`, `SwapNotActive`, `NotRecipient`, `NotSender`, `SwapExpired`, `SwapNotExpired`, `InvalidPreimage`, `EthTransferFailed`);
- the ERC-20 `lock` checks the allowance explicitly before writing state, in addition to `SafeERC20`;
- `_swaps` is internal and exposed through `getSwap`, instead of a public mapping;
- events are renamed and extended: `Locked`, `Claimed` (with preimage), `Refunded` (Lab 4 has `SwapCreated` / `SwapClaimed`);
- `nonReentrant` and checks-effects-interactions are applied to both claim and refund.

### Timelock ordering

Lab 4 gives each lock its own deadline on one chain. This project orders them across chains:

```text
T_mst = MST lock time + TIMELOCK_SECONDS + TIMELOCK_MARGIN_SECONDS
T_eth = T_mst - TIMELOCK_MARGIN_SECONDS
```

The MST always expires exactly the margin after the ETH, even if Bob locks late. If the remaining ETH window would be under a minute, the ETH lock is refused. This is required for the cross-chain flow: Bob needs time to claim the MST after Alice claims the ETH and reveals the secret.

## 2. Off-chain tooling differences

Lab 4 runs a sequence of small Hardhat scripts and asks the operator to copy values into `.env` by hand. This project adds a proper coordinator:

- **B1 deploy/config** — [`deployERC20HTLC.js`](scripts/deployERC20HTLC.js), [`deployETHHTLC.js`](scripts/deployETHHTLC.js), [`lib/deploy.js`](scripts/lib/deploy.js), [`checkConfig.js`](scripts/checkConfig.js). The RPC's chain id is checked before deployment; addresses are written to `.env` by [`lib/envFile.js`](scripts/lib/envFile.js), which preserves comments and unrelated keys.
- **B2 swap** — [`swap.js`](scripts/swap.js) and [`lib/protocol.js`](scripts/lib/protocol.js) `executeSwap`:
  - generate one secret and hashlock;
  - preflight balances and gas;
  - approve + lock MST;
  - read the lock back and verify **7 fields** (state, sender, recipient, token, amount, hashlock, timelock) before the second lock;
  - lock ETH with a deadline derived from the MST deadline;
  - claim ETH, read the revealed preimage from the `Claimed` event, claim MST;
  - save the preimage, hashlock and both swap ids to `.env`.
- **B3 observe** — [`status.js`](scripts/status.js) reads each chain independently with `observe`, labels each leg with `classify`, lists `validActions`, and only then compares the two records off-chain with `compareObservations`.
- **B4 recovery** — [`refund.js`](scripts/refund.js) / `refundSide` and [`claim.js`](scripts/claim.js) / `claimSide` refuse invalid actions with `ProtocolRefusal` before sending a transaction; `refund --wait` polls to expiry.
- **Reliability** — [`lib/tx.js`](scripts/lib/tx.js) waits for `CONFIRMATIONS` blocks and returns hash/block/explorer link for every step; [`lib/chain.js`](scripts/lib/chain.js) uses `NonceManager` so several sequential transactions from one account do not collide.

## 3. Browser UI (Task C)

Lab 4 has no UI. This project adds a single-page MetaMask app served by [`scripts/serveWeb.js`](scripts/serveWeb.js):

- connect/disconnect, acting-account switch (Alice/Bob), network switch (Sepolia/Arbitrum);
- the acting account is the signer: the page uses `provider.getSigner(address)`, so it can sign as Bob even while MetaMask's own menu shows Alice;
- only the current account's valid actions are shown, with claimable/refundable gating;
- detailed result banners under the buttons (7-field verification, preimage/hashlock, transaction hash, deadlines);
- demo mode for negative testing: all buttons are shown so an expired or duplicate claim can be demonstrated against the contract;
- read resilience: last-good snapshots, automatic retries with backoff, clear HTTP 429 messages, and a "Refund held MST" recovery button;
- shared protocol rules in [`web/htlc-core.js`](web/htlc-core.js), used by both the UI and the CLI.

## 4. Completed optional extensions

These go **beyond** the Lab 4 teaching example:

1. **Separate-chain deployment** — the extension Lab 4 itself suggests (MST on Sepolia, ETH on Arbitrum Sepolia).
2. **Timeout refunds** — the failure path Lab 4 explicitly leaves out.
3. **One-command swap orchestration** — deploy, swap, status, claim and refund without manual `.env` copy-paste.
4. **Independent cross-chain observation** — two separate reads and an explicit off-chain consistency check.
5. **Browser UI** — Task C, including role/network switching, inline feedback and a recovery button.
6. **Leftover-lock recovery** — `recover.js` scans `Locked` events and refunds expired locks when the swap ids were lost (added after abandoned testnet runs left funds in escrow; not a required protocol feature).
7. **Demo mode for negative tests** — shows every action so `SwapExpired`, `SwapNotActive` and similar reverts can be demonstrated.
8. **RPC-failure handling** — snapshot retention, retry/backoff, readable rate-limit errors.
9. **Dynamic fee handling** — EIP-1559 fees read from the target chain, with one retry at doubled fees after a “max fee per gas less than block base fee” rejection.

## 5. Known limitations and incomplete/non-required parts

No required Task A, B or C item is knowingly missing. The following are limitations, deliberate non-goals, or optional hardening that is not implemented:

### Protocol and trust model

- **No bridge, oracle, relayer or light client.** The two contracts never communicate; the shared secret is the only link, and the coordinator is trusted to carry it and to act on time.
- **The recipient must be online within the margin.** If Alice claims the ETH and Bob does not claim the MST before `T_mst`, Alice can refund the MST after expiry and ends with both assets; Bob loses the ETH. There is no on-chain penalty, bond or “anyone can claim for the recipient” path.
- **The preimage must stay secret from Bob until Alice claims the ETH.** If Bob learns it early, he can claim the MST first and then refund his own ETH after `T_eth`, taking both. The normal UI hides Bob's claim until the ETH claim reveals the preimage, but the CLI and demo mode can bypass that ordering.
- **Clock-skew assumption.** Deadlines use each chain's own block timestamp; the margin must be larger than expected skew between the chains.
- **Full claim/refund only.** No partial fills or partial refunds.
- **No fee-on-transfer / rebasing token support.** The escrow records the requested amount; a token that delivers less can break the payout accounting.
- **No admin, pause or upgrade path.** A bug cannot be patched; the contracts are intended for a testnet demo.
- **Contracts are unaudited.** Use testnet funds only.

### Client and operations

- **State lives in `.env` / `localStorage`.** Losing the ids or preimage means recovering from events or from the published claim; the UI needs one browser for both roles.
- **Local dev server only.** `scripts/serveWeb.js` is a local server and read-only RPC proxy; the page is not a production dApp.
- **Free RPC endpoints rate-limit.** The UI retries and keeps the last good snapshot, and `recover --chunk/--from-block` exists, but a dedicated RPC provider is still advisable.
- **MetaMask only.** No WalletConnect or mobile support; account switching is explicit (the page signs with the selected address).

### Testing gaps

- No fuzz or invariant testing, no mainnet fork, no browser end-to-end automation in CI, no gas benchmarks and no formal verification.
- The reentrancy test uses the ETH payout callback; a malicious ERC-20 token is not modelled.
- The 91 tests run on the local Hardhat network; the live testnet runs are manual integration checks.

## 6. Requirement status

| Requirement | Status | Evidence |
| --- | --- | --- |
| A1 ERC-20 lock | Complete | `ERC20HTLC.lock`, 32 tests in `test/ERC20HTLC.js` (A1/A3/A4/A5) |
| A2 ETH lock | Complete | `ETHHTLC.lock`, 30 tests in `test/ETHHTLC.js` (A2/A3/A4/A5) |
| A3 claim | Complete | `HTLCBase.claim`, boundary/wrong-caller tests |
| A4 refund | Complete | `HTLCBase.refund`, boundary/sender tests |
| A5 views and safety | Complete | `getSwap`, `isClaimable`, `isRefundable`, validation tests |
| B1 deployment and configuration | Complete | `deployERC20HTLC.js`, `deployETHHTLC.js`, `checkConfig.js` |
| B2 successful swap | Complete | `swap.js`, `protocol.executeSwap`, live run |
| B3 independent observation | Complete | `status.js`, `observe`, `compareObservations` |
| B4 timeout recovery | Complete | `refund.js`, `refundSide`, `--wait`; timeout group in `CrossChainProtocol.js` + 4 recovery tests |
| C browser UI | Complete | `web/index.html`, `web/app.js`, role/network switching, recovery button |

## 7. Verification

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

Live demo: both escrows deployed and a full swap completed on Ethereum Sepolia + Arbitrum Sepolia; timeout refunds and leftover recovery were exercised with testnet funds.
