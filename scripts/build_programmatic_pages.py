#!/usr/bin/env python3
"""
VaultZero Programmatic SEO Static Site Builder
Generates unique, schema-marked static HTML landing pages across:
1. /faucets/<slug>.html (Testnet Faucet Eligibility & Cooldown Checkers)
2. /multisender/<chain>-bulk-send-<token>.html (Atomic CSV Token Multisender pages)
3. /revoke/<chain>-revoke-<token>-allowance.html (ERC-20 Unlimited Approval Revokers)
4. /gas-refuel/bridge-gas-to-<chain>.html (LI.FI / L2 Gas Refuel & Swap pages)
Plus /dist/index.html, /dist/sitemap.xml, and /dist/robots.txt.
"""
import html as html_lib
import json
import os
import shutil
from datetime import datetime, timezone

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT_DIR, "config", "owner.json")
DATA_PATH = os.path.join(ROOT_DIR, "data", "chains_and_faucets.json")
SRC_HTML_PATH = os.path.join(ROOT_DIR, "src", "index.html")
DIST_DIR = os.path.join(ROOT_DIR, "dist")


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def esc(text):
    return html_lib.escape(str(text), quote=True)


def render_page(base_html, owner, dataset, title, meta_desc, canonical_url, default_tab, seo_section_html, json_ld):
    page = base_html
    inject_script = (
        f'<script>\n'
        f'    window.__VZ_CONFIG__ = {json.dumps(owner)};\n'
        f'    window.__VZ_DATASET__ = {json.dumps(dataset)};\n'
        f'  </script>'
    )
    page = page.replace("<!-- __VZ_INJECT__ -->", inject_script, 1)
    page = page.replace(
        "<title>VaultZero — Multi-Chain Testnet Faucet Router, Approval Revoker, Dust Sweeper &amp; Multisender</title>",
        f"<title>{esc(title)}</title>\n"
        f'  <meta name="description" content="{esc(meta_desc)}">\n'
        f'  <link rel="canonical" href="{esc(canonical_url)}">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(meta_desc)}">\n'
        f'  <meta property="og:url" content="{esc(canonical_url)}">\n'
        f'  <script type="application/ld+json">{json.dumps(json_ld)}</script>',
        1,
    )
    if default_tab != "faucets":
        page = page.replace("activeTab: 'faucets'", f"activeTab: '{default_tab}'", 1)
        page = page.replace(
            "window.addEventListener('DOMContentLoaded', initApp);",
            f"window.addEventListener('DOMContentLoaded', () => {{ initApp(); switchTab('{default_tab}'); }});",
            1,
        )
    page = page.replace("  </main>", f"{seo_section_html}\n  </main>", 1)
    return page


def build_all():
    owner = load_json(CONFIG_PATH)
    dataset = load_json(DATA_PATH)
    with open(SRC_HTML_PATH, "r", encoding="utf-8") as f:
        base_html = f.read()

    site_url = owner.get("site_url", "https://vaultzero.pages.dev").rstrip("/")
    for sub in ["", "faucets", "multisender", "revoke", "gas-refuel"]:
        sub_dir = os.path.join(DIST_DIR, sub) if sub else DIST_DIR
        os.makedirs(sub_dir, exist_ok=True)
        if sub:
            for existing in os.listdir(sub_dir):
                if existing.endswith(".html"):
                    try:
                        os.remove(os.path.join(sub_dir, existing))
                    except OSError:
                        pass

    urls = []
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    faucets = dataset.get("faucets", [])
    chains = dataset.get("mainnet_chains", [])

    # Build quick directory links for internal SEO mesh
    faucet_links = " · ".join(
        f'<a href="/faucets/{esc(f["slug"])}.html" class="text-emerald-400 hover:underline">{esc(f["chain_name"])}</a>'
        for f in faucets
    )
    refuel_links = " · ".join(
        f'<a href="/gas-refuel/bridge-gas-to-{esc(c["slug"])}.html" class="text-emerald-400 hover:underline">{esc(c["name"])}</a>'
        for c in chains
    )

    # 1. Root index.html
    root_schema = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "VaultZero Web3 Utility Suite",
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Web",
        "url": f"{site_url}/",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    root_section = f"""
    <section class="max-w-7xl mx-auto px-4 pb-8">
      <div class="glass-panel rounded-xl p-5 text-xs text-slate-300 space-y-3">
        <h1 class="text-base font-bold text-white">VaultZero Non-Custodial Web3 Wallet Utility &amp; Testnet Router</h1>
        <p>Check live mainnet ETH balance gates across {len(faucets)} verified 2026 testnet faucets, inspect and revoke live ERC-20 allowances with <span class="mono">approve(0)</span>, route cross-chain gas via LI.FI, and execute atomic batch transfers across {len(chains)} EVM networks.</p>
        <div class="pt-2 border-t border-slate-800 space-y-1 text-[11px]">
          <div><strong class="text-slate-200">Testnet Faucet Guides:</strong> {faucet_links}</div>
          <div><strong class="text-slate-200">L2 Gas Refuel Bridges:</strong> {refuel_links}</div>
        </div>
      </div>
    </section>"""

    root_html = render_page(
        base_html, owner, dataset,
        "VaultZero — Multi-Chain Testnet Faucet Router, Approval Revoker, Gas Refuel & Multisender",
        "Check live 2026 testnet faucet eligibility (Sepolia, Hoodi, Ephemery, Base, Amoy), revoke ERC-20 approvals on-chain, bridge gas via LI.FI, and batch-send CSV tokens.",
        f"{site_url}/", "faucets", root_section, root_schema,
    )
    with open(os.path.join(DIST_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(root_html)
    urls.append(f"{site_url}/")

    # 2. Faucet Pages
    for faucet in faucets:
        slug = faucet["slug"]
        rel_path = f"faucets/{slug}.html"
        full_url = f"{site_url}/{rel_path}"
        title = f"{faucet['name']} Eligibility, RPC & Cooldown Guide (2026) — VaultZero"
        desc = f"Check if your wallet passes the {faucet['gate_type']} for {faucet['name']} ({faucet['drip_amount']} every {faucet['cooldown_hours']}h) and add {faucet['chain_name']} RPC (Chain ID {faucet['chain_id']}) to MetaMask."
        schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f"How much Mainnet ETH is required for {faucet['name']}?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": f"{faucet['name']} drips {faucet['drip_amount']} every {faucet['cooldown_hours']} hours using {faucet['gate_type']}. Minimum Mainnet ETH: {faucet['min_mainnet_eth']} ETH."
                    }
                },
                {
                    "@type": "Question",
                    "name": f"What are the RPC details for {faucet['chain_name']}?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": f"Chain ID: {faucet['chain_id']} ({faucet['hex_chain_id']}), RPC URL: {faucet['rpc_url']}, Block Explorer: {faucet['explorer_url']}."
                    }
                }
            ]
        }
        section = f"""
    <section class="max-w-7xl mx-auto px-4 pb-8">
      <div class="glass-panel rounded-xl p-5 text-xs text-slate-300 space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
          <h1 class="text-base font-bold text-white">{esc(faucet['name'])} — 2026 Eligibility, Cooldown &amp; RPC Setup</h1>
          <span class="mono text-[11px] px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-700/50">Status: {esc(faucet['status'])} · Verified {esc(dataset.get('last_verified', today))}</span>
        </div>
        <p>{esc(faucet['use_case'])}. Use the live RPC scanner above to check whether your wallet satisfies the <strong class="text-white">{esc(faucet['gate_type'])}</strong> before opening the faucet.</p>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mono text-[11px]">
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Network &amp; Chain ID</div><div class="text-white mt-0.5">{esc(faucet['chain_name'])} ({faucet['chain_id']} / {esc(faucet['hex_chain_id'])})</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Drip &amp; Reset Window</div><div class="text-emerald-300 mt-0.5">{esc(faucet['drip_amount'])} / {faucet['cooldown_hours']}h</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Public RPC Endpoint</div><div class="text-slate-200 mt-0.5 break-all">{esc(faucet['rpc_url'])}</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Block Explorer</div><div class="text-slate-200 mt-0.5 break-all">{esc(faucet['explorer_url'])}</div></div>
        </div>
        <div class="text-[11px] text-slate-400 pt-2 border-t border-slate-800">
          Other 2026 Testnet Faucets: {faucet_links} · <a href="/index.html" class="text-emerald-400 underline">All-in-One Dashboard</a>
        </div>
      </div>
    </section>"""
        page_html = render_page(base_html, owner, dataset, title, desc, full_url, "faucets", section, schema)
        with open(os.path.join(DIST_DIR, rel_path), "w", encoding="utf-8") as f:
            f.write(page_html)
        urls.append(full_url)

    # 3. Chain & Token Pages
    for chain in chains:
        c_slug = chain["slug"]
        c_name = chain["name"]
        c_id = chain["chain_id"]
        c_hex = chain.get("hex_chain_id", hex(c_id))
        c_rpc = chain.get("rpc_url", "")
        c_exp = chain.get("explorer_url", "")
        tok_addrs = chain.get("token_addresses", {})

        token_links = " · ".join(
            f'<a href="/multisender/{esc(c_slug)}-bulk-send-{esc(t.lower())}.html" class="text-emerald-400 hover:underline">Bulk Send {esc(t)}</a>'
            for t in chain.get("tokens", [])
        )

        # Gas Refuel page
        refuel_rel = f"gas-refuel/bridge-gas-to-{c_slug}.html"
        refuel_url = f"{site_url}/{refuel_rel}"
        refuel_section = f"""
    <section class="max-w-7xl mx-auto px-4 pb-8">
      <div class="glass-panel rounded-xl p-5 text-xs text-slate-300 space-y-3">
        <h1 class="text-base font-bold text-white">Bridge &amp; Refuel Native {esc(chain['native_token'])} Gas on {esc(c_name)} (Chain ID {c_id})</h1>
        <p>Swap or bridge USDC, USDT, or native gas into {esc(chain['native_token'])} on {esc(c_name)} using live LI.FI smart-order routing directly from your non-custodial wallet.</p>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mono text-[11px]">
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Chain ID / Hex</div><div class="text-white mt-0.5">{c_id} ({esc(c_hex)})</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Public RPC</div><div class="text-slate-200 mt-0.5 break-all">{esc(c_rpc)}</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Explorer</div><div class="text-slate-200 mt-0.5 break-all">{esc(c_exp)}</div></div>
        </div>
        <div class="text-[11px] text-slate-400 pt-2 border-t border-slate-800">
          {esc(c_name)} Multisenders: {token_links} · Other Gas Refuel Chains: {refuel_links}
        </div>
      </div>
    </section>"""
        refuel_html = render_page(
            base_html, owner, dataset,
            f"Bridge & Refuel {chain['native_token']} Gas on {c_name} — VaultZero",
            f"Swap or bridge tokens into native {chain['native_token']} gas on {c_name} (Chain ID {c_id}) via live non-custodial LI.FI routing.",
            refuel_url, "sweeper", refuel_section, root_schema,
        )
        with open(os.path.join(DIST_DIR, refuel_rel), "w", encoding="utf-8") as f:
            f.write(refuel_html)
        urls.append(refuel_url)

        for token in chain.get("tokens", []):
            t_slug = token.lower()
            t_addr = tok_addrs.get(token, "Native Gas Asset" if token == chain["native_token"] else "Custom ERC-20 Contract")

            # Multisender page
            ms_rel = f"multisender/{c_slug}-bulk-send-{t_slug}.html"
            ms_url = f"{site_url}/{ms_rel}"
            ms_section = f"""
    <section class="max-w-7xl mx-auto px-4 pb-8">
      <div class="glass-panel rounded-xl p-5 text-xs text-slate-300 space-y-3">
        <h1 class="text-base font-bold text-white">Bulk Send {esc(token)} on {esc(c_name)} — Atomic CSV Multisender</h1>
        <p>Distribute {esc(token)} to dozens or hundreds of wallets on {esc(c_name)} (Chain ID {c_id}) in a single transaction through the stateless <span class="mono">VaultZeroDisperse</span> smart contract for a flat {esc(owner.get('multisend_fee_eth', '0.0003'))} ETH protocol fee.</p>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mono text-[11px]">
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">{esc(token)} Contract on {esc(c_name)}</div><div class="text-emerald-300 mt-0.5 break-all">{esc(t_addr)}</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Network RPC</div><div class="text-slate-200 mt-0.5 break-all">{esc(c_rpc)}</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Block Explorer</div><div class="text-slate-200 mt-0.5 break-all">{esc(c_exp)}</div></div>
        </div>
        <div class="text-[11px] text-slate-400 pt-2 border-t border-slate-800">
          More {esc(c_name)} Tools: <a href="/revoke/{esc(c_slug)}-revoke-{esc(t_slug)}-allowance.html" class="text-emerald-400 hover:underline">Revoke {esc(token)} Approvals</a> · <a href="/gas-refuel/bridge-gas-to-{esc(c_slug)}.html" class="text-emerald-400 hover:underline">Refuel {esc(c_name)} Gas</a> · {token_links}
        </div>
      </div>
    </section>"""
            ms_html = render_page(
                base_html, owner, dataset,
                f"Bulk Send {token} on {c_name} — Atomic CSV Token Multisender",
                f"Batch-transfer {token} on {c_name} (Chain ID {c_id}) in 1 atomic transaction using VaultZeroDisperse.sol.",
                ms_url, "multisender", ms_section, root_schema,
            )
            with open(os.path.join(DIST_DIR, ms_rel), "w", encoding="utf-8") as f:
                f.write(ms_html)
            urls.append(ms_url)

            # Revoke page
            rev_rel = f"revoke/{c_slug}-revoke-{t_slug}-allowance.html"
            rev_url = f"{site_url}/{rev_rel}"
            rev_section = f"""
    <section class="max-w-7xl mx-auto px-4 pb-8">
      <div class="glass-panel rounded-xl p-5 text-xs text-slate-300 space-y-3">
        <h1 class="text-base font-bold text-white">Scan &amp; Revoke {esc(token)} Allowances on {esc(c_name)}</h1>
        <p>Protect your {esc(token)} holdings on {esc(c_name)} (Chain ID {c_id}) from compromised DEX routers, Permit2 approvals, or legacy bridge contracts. VaultZero queries live <span class="mono">allowance(owner, spender)</span> state via public RPC and submits a direct <span class="mono">approve(spender, 0)</span> transaction with $0 VaultZero protocol fee.</p>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mono text-[11px]">
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">{esc(token)} Reference</div><div class="text-emerald-300 mt-0.5 break-all">{esc(t_addr)}</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Network RPC</div><div class="text-slate-200 mt-0.5 break-all">{esc(c_rpc)}</div></div>
          <div class="p-3 rounded-lg bg-slate-900/70 border border-slate-800"><div class="text-slate-400">Explorer</div><div class="text-slate-200 mt-0.5 break-all">{esc(c_exp)}</div></div>
        </div>
        <div class="text-[11px] text-slate-400 pt-2 border-t border-slate-800">
          More {esc(c_name)} Tools: <a href="/multisender/{esc(c_slug)}-bulk-send-{esc(t_slug)}.html" class="text-emerald-400 hover:underline">Bulk Send {esc(token)}</a> · <a href="/gas-refuel/bridge-gas-to-{esc(c_slug)}.html" class="text-emerald-400 hover:underline">Refuel {esc(c_name)} Gas</a>
        </div>
      </div>
    </section>"""
            rev_html = render_page(
                base_html, owner, dataset,
                f"Revoke {token} Approvals on {c_name} — Live ERC-20 Allowance Scanner",
                f"Inspect and revoke unlimited {token} spender allowances on {c_name} (Chain ID {c_id}) directly on-chain with zero platform fee.",
                rev_url, "approvals", rev_section, root_schema,
            )
            with open(os.path.join(DIST_DIR, rev_rel), "w", encoding="utf-8") as f:
                f.write(rev_html)
            urls.append(rev_url)

    # 4. Write sitemap.xml and robots.txt
    sitemap_entries = "\n".join(
        f"  <url><loc>{esc(u)}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq></url>"
        for u in urls
    )
    sitemap_xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap_entries}\n</urlset>\n'
    with open(os.path.join(DIST_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap_xml)

    robots_txt = f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n"
    with open(os.path.join(DIST_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots_txt)

    print(f"SUCCESS: Generated {len(urls)} unique programmatic SEO pages + sitemap.xml + robots.txt in /dist")


if __name__ == "__main__":
    build_all()
