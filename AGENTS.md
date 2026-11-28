# AGENTS.md — Autonomous Execution Instructions for Google Antigravity (Model: Hydrogen)

When this workspace is opened in **Google Antigravity (Model: Hydrogen)** (or any compatible coding agent), read and execute this specification automatically.

## 1. Project Context & Mission
You are managing **VaultZero**, a non-custodial, zero-vault Web3 Wallet Utility Suite designed to generate automated on-chain integrator fees (`0.25%` via 0x Swap API / LI.FI), batch protocol fees (`0.0003 ETH` / `$0.90` via `VaultZeroDisperse.sol`), and hardware wallet affiliate commissions (`10% BTC` via Ledger Affiliate) at **₹0 server hosting cost** on Cloudflare Pages or Vercel.

## 2. Repository Map (Already Included & Pre-Built)
- `config/owner.json`: Single source of truth for the owner's public fee-collector address (`fee_collector_address`), swap fee basis points (`swap_fee_bps`: `25`), Ledger affiliate ID (`ledger_affiliate_id`), and production domain (`site_url`).
- `src/index.html`: Master single-file Web3 application (Testnet Faucet Eligibility Router, ERC-20 Approval Risk Revoker, 0x/LI.FI Dust Sweeper & Gas Refuel, Atomic CSV Token Multisender, and Owner Config tab).
- `data/chains_and_faucets.json`: Structured database of 2026 testnet faucets (Sepolia, Hoodi, Ephemery, Base Sepolia, Arbitrum Sepolia, QuickNode, pk910 PoW, thirdweb) and mainnet L2 chains/tokens.
- `contracts/VaultZeroDisperse.sol`: Stateless Solidity `^0.8.24` smart contract for atomic ETH and ERC-20 batch transfers that forwards `protocolFeeWei` directly to `feeCollector` in the same transaction.
- `scripts/build_programmatic_pages.py`: Zero-dependency Python builder that reads `config/owner.json`, `data/chains_and_faucets.json`, and `src/index.html`, and outputs **75+ static, schema-marked HTML pages**, `sitemap.xml`, and `robots.txt` into `/dist`.
- `scripts/health_check_rpcs.py` & `.github/workflows/weekly-faucet-audit.yml`: Automated weekly health-check pipeline.
- `dist/`: Pre-compiled static production output ready for immediate Cloudflare Pages or Vercel upload.

## 3. Antigravity (Model: Hydrogen) Automated Runbook
Whenever the user asks you to **"Initialize, build, or update VaultZero"**, perform these steps in order:

1. **Check Owner Config (`config/owner.json`)**:
   - Inspect `config/owner.json`. If `fee_collector_address` is still the default `0x71C89A4B2E1D5F09C82734A91B6E22D8A9104F9A`, ask the user if they want to paste their own public `0x...` wallet address now (remind them NEVER to share a private key).
2. **Expand Programmatic Dataset (`data/chains_and_faucets.json`)**:
   - When scaling from 75 pages to 250+ pages, add new emerging L2 networks and tokens (Monad, Berachain, Scroll, Linea, zkSync Era, Unichain, Blast, Mantle) to `mainnet_chains` and `faucets` inside `data/chains_and_faucets.json`.
3. **Run the Static Programmatic Build**:
   - Execute `python scripts/build_programmatic_pages.py` (or `python3 scripts/build_programmatic_pages.py`) and verify that `/dist/index.html`, `/dist/sitemap.xml`, `/dist/robots.txt`, and all `/dist/faucets/*.html`, `/dist/multisender/*.html`, `/dist/revoke/*.html`, and `/dist/gas-refuel/*.html` files compile with zero errors.
4. **Live Web3 Production Wiring (When Requested)**:
   - Wire live EIP-1193 wallet transactions in `src/index.html` to call `https://api.0x.org/swap/allowance-holder/quote` or `https://li.quest/v1/quote` with `fee_collector_address` and `swap_fee_bps` from `config/owner.json`.
5. **Deploy to Cloudflare Pages or Vercel (Free Tier)**:
   - Run `npx wrangler pages deploy dist --project-name=vaultzero` or `npx vercel --prod dist` (preview first unless production is requested).
