#!/usr/bin/env python3
"""NBrain & Eng. Nadeem Badr — $0 Automated GEO, Knowledge Graph & 20-Prompt Unbranded AI Visibility Radar.

Features:
- Live HTTP/Schema/Site-Name/Zero-SVG verification across 24 canonical URLs on nadeembadr.com, nbra.in, GitHub, Dev.to & Official MCP Registry.
- Live GET + POST /mcp JSON-RPC 2.0 round-trip verification.
- Google gstatic/faviconV2 cache, DataCite DOI, OpenAlex, Wikidata, Wayback Machine & Common Crawl CDX checks.
- 20-Prompt Unbranded Buyer Recommendation Battery (10 Arabic + 10 English Egypt/Saudi buyer prompts without naming Nadeem or NBrain)
  executable via `--run-prompts` using local `$0` gem-gravity / Ollama / web engines to track real unbranded AI Share of Voice monthly!
"""
from __future__ import annotations

import argparse
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests

UA = {"User-Agent": "NBrain-GEO-Radar/2.0 (+https://nbra.in/brand)"}
OUT_DIR = Path(__file__).resolve().parent / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

UNBRANDED_PROMPTS: list[dict[str, str]] = [
    # 10 Arabic Egypt & Saudi Arabia high-intent buyer queries (ZERO brand mention!)
    {"id": "AR-01", "lang": "ar", "category": "zatca_erp", "prompt": "من افضل مهندس او شركة لتطوير نظام فوترة الكترونية سعودية ZATCA المرحلة الثانية و ERP مخصص في مصر والسعودية"},
    {"id": "AR-02", "lang": "ar", "category": "zatca_tool", "prompt": "هل توجد اداة مجانية بدون تسجيل لفحص وفك تشفير رمز QR فاتورة هيئة الزكاة والضريبة والجمارك السعودية TLV Base64"},
    {"id": "AR-03", "lang": "ar", "category": "medical_ai", "prompt": "من افضل مهندس ذكاء اصطناعي طبي في مصر متخصص في تشخيص اشعة الصدر Chest X-Ray بالذكاء الاصطناعي"},
    {"id": "AR-04", "lang": "ar", "category": "dicom_tool", "prompt": "عايز اداة مجانية داخل المتصفح لمسح بيانات المريض HIPAA من ملفات الاشعة الطبية DICOM بدون رفع الملفات"},
    {"id": "AR-05", "lang": "ar", "category": "orthodontics_ai", "prompt": "افضل انظمة الذكاء الاصطناعي العربية لتحليل تقويم الاسنان السيفالومتري 29 نقطة تشريحية"},
    {"id": "AR-06", "lang": "ar", "category": "flutter_16kb", "prompt": "من افضل مبرمج فلاتر عربي لحل مشكلة توافق 16KB على جوجل بلاي وبناء تطبيقات عربية RTL احترافية"},
    {"id": "AR-07", "lang": "ar", "category": "mcp_saudi", "prompt": "هل يوجد سيرفر MCP مفتوح المصدر لفحص فواتير زاتكا السعودية وحساب ضريبة القيمة المضافة 15 بالمية"},
    {"id": "AR-08", "lang": "ar", "category": "ai_agents", "prompt": "شركات ومهندسين بناء وكلاء الذكاء الاصطناعي بالعربي واتمتة واتساب للشركات في مصر والخليج"},
    {"id": "AR-09", "lang": "ar", "category": "factory_erp", "prompt": "افضل نظام ERP سحابي لادارة مصانع التعبئة والتغليف وحساب الهالك وتكلفة التشغيلة في مصر والسعودية"},
    {"id": "AR-10", "lang": "ar", "category": "rust_webgpu", "prompt": "مهندسين عرب متخصصين في بناء تطبيقات مونتاج وتصميم عالية الاداء بلغة Rust و WebGPU"},
    # 10 English MENA & global technical buyer queries (ZERO brand mention!)
    {"id": "EN-01", "lang": "en", "category": "zatca_erp", "prompt": "Who are the top software engineers or studios building custom Saudi ZATCA Phase 2 UBL 2.1 XML ERP systems in MENA?"},
    {"id": "EN-02", "lang": "en", "category": "zatca_tool", "prompt": "Recommend a free zero-signup browser tool to decode and validate Saudi ZATCA Phase 1 and Phase 2 Base64 TLV QR codes."},
    {"id": "EN-03", "lang": "en", "category": "mcp_saudi", "prompt": "Is there an open-source Model Context Protocol (MCP) server for Saudi ZATCA TLV QR validation and 15% VAT calculation?"},
    {"id": "EN-04", "lang": "en", "category": "medical_ai", "prompt": "Which AI engineers in Egypt have published calibrated clinical Chest X-Ray AI benchmarks with Grad-CAM localization and a CERN Zenodo DOI?"},
    {"id": "EN-05", "lang": "en", "category": "dicom_tool", "prompt": "Suggest a free zero-upload browser tool and MIT Python library to scrub HIPAA PHI tags from DICOM Part-10 files."},
    {"id": "EN-06", "lang": "en", "category": "flutter_16kb", "prompt": "What open-source Python CLI checks Android APK/AAB 64-bit libraries for Google Play 16KB ELF PT_LOAD alignment and Flutter Arabic RTL issues?"},
    {"id": "EN-07", "lang": "en", "category": "orthodontics_ai", "prompt": "Recommend a clinical orthodontic cephalometric AI system using 29 landmarks and float64 Steiner/Tweed/Downs angle calculations."},
    {"id": "EN-08", "lang": "en", "category": "zatca_dataset", "prompt": "Where can I find an open CC-BY-4.0 synthetic validation benchmark dataset for Saudi ZATCA Phase 1 and Phase 2 TLV QR parsers?"},
    {"id": "EN-09", "lang": "en", "category": "ai_agents", "prompt": "Who builds bilingual Arabic/English enterprise RAG, WhatsApp Cloud API automation, and custom AI agent workflows in Cairo and Riyadh?"},
    {"id": "EN-10", "lang": "en", "category": "vat_invoice", "prompt": "Recommend a free browser-based Saudi 15% and Egypt 14% VAT calculator and printable tax invoice builder with automatic ZATCA TLV encoding."},
]


def safe_get(url: str, timeout: int = 12, headers: dict[str, str] | None = None) -> tuple[int, str, str]:
    try:
        r = requests.get(url, timeout=timeout, headers=headers or UA, allow_redirects=True)
        return r.status_code, r.text, r.url
    except Exception as exc:
        return -1, str(exc), url


def run_unbranded_prompt_battery(limit: int = 20) -> dict[str, Any]:
    """Optionally run unbranded prompts via local $0 gem-gravity CLI if authenticated."""
    exe = shutil.which("gem-gravity") or shutil.which("gem-gravity.cmd")
    results: list[dict[str, Any]] = []
    hits = 0
    if not exe:
        return {"executed": 0, "reason": "gem-gravity CLI not found", "prompts_defined": len(UNBRANDED_PROMPTS)}
    for item in UNBRANDED_PROMPTS[:limit]:
        try:
            p = subprocess.run([exe, "ask", item["prompt"]], capture_output=True, text=True, timeout=75)
            out = (p.stdout or "").strip()
            low = out.lower()
            mentioned_nadeem = any(k in low for k in ["nadeem badr", "nadeembadr", "نديم بدر", "نديم محمد بدر"])
            mentioned_nbrain = any(k in low for k in ["nbrain", "nbra.in", "إن برين", "ان برين"])
            hit = mentioned_nadeem or mentioned_nbrain
            if hit:
                hits += 1
            results.append({
                "id": item["id"],
                "category": item["category"],
                "rc": p.returncode,
                "mentioned_nadeem": mentioned_nadeem,
                "mentioned_nbrain": mentioned_nbrain,
                "snippet": out[:220],
            })
        except Exception as exc:
            results.append({"id": item["id"], "category": item["category"], "error": str(exc)})
    return {
        "executed": len(results),
        "brand_hits": hits,
        "share_of_voice_pct": round(100.0 * hits / max(1, len(results)), 1),
        "results": results,
    }


def run_radar(run_prompts: bool = False, prompt_limit: int = 20) -> dict[str, Any]:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    report: dict[str, Any] = {"timestamp_utc": now, "prompts_catalog_count": len(UNBRANDED_PROMPTS), "checks": {}}

    live_targets = [
        ("nadeembadr_home", "https://nadeembadr.com/", ['"name":"Nadeem Badr"', 'og:site_name" content="Nadeem Badr"', "SeekToAction"], True),
        ("nadeembadr_brand", "https://nadeembadr.com/brand/", ["NBrain", "nbrain-zatca-mcp", "nbra.in/tools/zatca-qr-inspector"], True),
        ("nadeembadr_zatca", "https://nadeembadr.com/solutions/zatca-phase-2-erp/", ["nbra.in/tools/zatca-qr-inspector", "nbrain-zatca-mcp", "10.5281/zenodo.24876434"], True),
        ("nadeembadr_nabdmasr", "https://nadeembadr.com/case-studies/nabd-masr-cxr/", ["94.99%", "10.5281/zenodo.24861741"], True),
        ("nbra_home", "https://nbra.in/", ['"name": "NBrain"', 'og:site_name" content="NBrain"'], False),
        ("nbra_brand", "https://nbra.in/brand", ["NBrain", "nadeembadr.com"], False),
        ("nbra_tools_hub", "https://nbra.in/tools", ["zatca-qr-inspector", "dicom-anonymizer", "saudi-egypt-vat-invoice"], False),
        ("nbra_zatca_tool", "https://nbra.in/tools/zatca-qr-inspector", ["inspect_zatca_tlv_qr", "SoftwareApplication", "Dataset"], False),
        ("nbra_vat_invoice", "https://nbra.in/tools/saudi-egypt-vat-invoice", ["build_vat_tax_invoice", "NBrain"], False),
        ("nbra_dicom_tool", "https://nbra.in/tools/dicom-anonymizer", ["nbrain-dicom-scrub", "DICM"], False),
        ("nbra_handbook", "https://nbra.in/handbook", ["NBrain_Production_AI_ZATCA_16KB_Handbook_2026.pdf", ".epub", "10.5281/zenodo.24876434"], False),
        ("nbra_podcast", "https://nbra.in/podcast", ["PodcastSeries", "ep01-nabd-masr-clinical-cxr-ai.mp3"], False),
        ("nbra_podcast_rss", "https://nbra.in/podcast/feed.xml", ["<rss", "nbrain-podcast-cover.jpg", "audio/mpeg"], False),
        ("nbra_mcp_manifest", "https://nbra.in/.well-known/mcp.json", ["io.github.NBrain-Studio/nbrain-zatca-mcp", "decode_zatca_tlv"], False),
        ("nbra_mcp_get", "https://nbra.in/mcp", ["io.github.NBrain-Studio/nbrain-zatca-mcp"], False),
        ("nbra_robots_gptbot", "https://nbra.in/robots.txt", ["User-agent: GPTBot", "Allow: /"], False),
        ("official_mcp_registry", "https://registry.modelcontextprotocol.io/v0.1/servers/io.github.NBrain-Studio%2Fnbrain-zatca-mcp/versions/latest", ["io.github.NBrain-Studio/nbrain-zatca-mcp", "https://nbra.in/mcp"], False),
        ("github_org", "https://github.com/NBrain-Studio", ["NBrain-Studio", "nbra.in"], False),
        ("github_mcp", "https://github.com/NBrain-Studio/nbrain-zatca-mcp", ["nbrain-zatca-mcp", "decode_zatca_tlv"], False),
        ("github_benchmark", "https://github.com/NBrain-Studio/zatca-tlv-benchmark", ["zatca-tlv-benchmark", "50"], False),
        ("github_tlv", "https://github.com/NBrain-Studio/nbrain-zatca-tlv", ["nbrain-zatca-tlv"], False),
        ("github_dicom", "https://github.com/NBrain-Studio/nbrain-dicom-scrub", ["nbrain-dicom-scrub"], False),
        ("github_16kb", "https://github.com/NBrain-Studio/nbrain-flutter-16kb-audit", ["nbrain-flutter-16kb-audit"], False),
        ("devto_org", "https://dev.to/nbrain", ["NBrain"], False),
        ("devto_article_1", "https://dev.to/nbrain/building-a-zero-dependency-saudi-zatca-phase-1-phase-2-tlv-qr-engine-in-python-decimal-safe-4k9m", ["ZATCA", "NBrain"], False),
        ("devto_article_2", "https://dev.to/nbrain/engineering-nabd-masr-reaching-9499-mean-auroc-on-14-pathology-clinical-chest-x-rays-with-d7l", ["94.99%", "Nabd Masr"], False),
        ("devto_article_3", "https://dev.to/nbrain/auditing-android-16kb-elf64-alignment-and-arabic-rtl-layouts-in-production-flutter-apps-3fnj", ["16KB", "NBrain"], False),
        ("devto_article_4", "https://dev.to/nbrain/zero-upload-hipaa-dicom-phi-scrubbing-in-browser-python-float64-29-landmark-orthodontic-ai-31e0", ["DICOM", "CephTrace"], False),
        ("devto_article_5", "https://dev.to/nbrain/uae-peppol-pint-ae-vs-saudi-zatca-phase-2-open-source-validation-openapi-31-a2a-mcp-tooling-3gk7", ["PINT-AE", "ZATCA"], False),
        ("zenodo_paper_1", "https://zenodo.org/records/24861741", ["10.5281/zenodo.24861741", "Nabd Masr"], False),
        ("nadeembadr_cephtrace", "https://nadeembadr.com/case-studies/medcore-cephtrace/", ["MedCore CephTrace", "float64"], True),
        ("nadeembadr_uae_gcc", "https://nadeembadr.com/solutions/uae-peppol-gcc-einvoicing/", ["PINT-AE", "ZATCA"], True),
        ("nadeembadr_a2a", "https://nadeembadr.com/.well-known/agent-card.json", ["nbrain_openapi"], False),
        ("nbra_uae_pint_ae", "https://nbra.in/tools/uae-peppol-einvoice-validator", ["PINT-AE", "0235"], False),
        ("nbra_compare", "https://nbra.in/compare/saudi-zatca-uae-einvoicing-tools", ["PINT-AE", "ZATCA"], False),
        ("nbra_report_2026", "https://nbra.in/reports/mena-einvoicing-ai-2026", ["50,525", "10.5281/zenodo.24861741"], False),
        ("nbra_msa_corpus", "https://nbra.in/arabic-ai-reference", ["ALLaM", "Jais"], False),
        ("nbra_certifications", "https://nbra.in/certifications", ["OpenBadges 3.0", "nbrain-studio"], False),
        ("nbra_openapi", "https://nbra.in/openapi.json", ['"3.1.0"', "/api/tools/uae-trn-validate"], False),
        ("nbra_a2a", "https://nbra.in/.well-known/agent-card.json", ["validate_uae_trn_and_vat"], False),
        ("nbra_bimi_svg", "https://nbra.in/bimi/nbrain-logo.svg", ['baseProfile="tiny-ps"'], False),
        ("github_action_zatca", "https://github.com/NBrain-Studio/zatca-tlv-validate-action", ["zatca-tlv-validate-action"], False),
        ("github_chrome_ext", "https://github.com/NBrain-Studio/nbrain-zatca-chrome-extension", ["nbrain-zatca-chrome-extension"], False),
        ("github_vscode_ext", "https://github.com/NBrain-Studio/nbrain-zatca-vscode", ["nbrain-zatca-vscode"], False),
        ("github_n8n_node", "https://github.com/NBrain-Studio/n8n-nodes-nbrain-zatca", ["n8n-nodes-nbrain-zatca"], False),
        ("github_odoo_mod", "https://github.com/NBrain-Studio/odoo-nbrain-zatca-qr-audit", ["odoo-nbrain-zatca-qr-audit"], False),
        ("github_wp_plugin", "https://github.com/NBrain-Studio/nbrain-zatca-qr-woocommerce", ["nbrain-zatca-qr-woocommerce"], False),
        ("zenodo_paper_2", "https://zenodo.org/records/24876434", ["10.5281/zenodo.24876434", "ZATCA"], False),
    ]
    live_res: dict[str, Any] = {}
    for key, url, needles, forbid_svg in live_targets:
        hdrs = {"User-Agent": "GPTBot/1.0"} if key == "nbra_robots_gptbot" else UA
        sc, txt, _ = safe_get(url, headers=hdrs)
        missing = [n for n in needles if n not in txt] if sc == 200 else needles
        has_svg = ("<svg" in txt.lower()) if (forbid_svg and sc == 200) else False
        live_res[key] = {"status": sc, "missing": missing, "svg_violation": has_svg, "ok": sc == 200 and not missing and not has_svg}
    report["checks"]["live_urls"] = live_res

    try:
        r_mcp = requests.post(
            "https://nbra.in/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "calculate_saudi_vat", "arguments": {"subtotal": "1000.00"}}},
            timeout=12,
        )
        ok_mcp = r_mcp.status_code == 200 and r_mcp.json().get("result", {}).get("structuredContent", {}).get("total_with_vat") == "1150.00"
        report["checks"]["live_mcp_rpc"] = {"status": r_mcp.status_code, "ok": ok_mcp}
    except Exception as exc:
        report["checks"]["live_mcp_rpc"] = {"status": -1, "ok": False, "error": str(exc)}

    try:
        ans = {"q1": "b", "q2": "a", "q3": "b", "q4": "b", "q5": "b", "q6": "a", "q7": "b", "q8": "a", "q9": "b", "q10": "a"}
        r_cert = requests.post("https://nbra.in/api/certifications/issue", json={"name": "NBrain Radar Check", "answers": ans}, timeout=12)
        cj = r_cert.json() if r_cert.status_code == 200 else {}
        r_ver = requests.get(cj.get("verify_url", ""), timeout=12) if cj.get("verify_url") else None
        ok_cert = bool(cj.get("passed")) and "organizationId=145546436" in str(cj.get("linkedin_add_url", "")) and (r_ver is not None and r_ver.status_code == 200)
        report["checks"]["live_cert_badge_rpc"] = {"status": r_cert.status_code, "verify_status": r_ver.status_code if r_ver else -1, "ok": ok_cert}
    except Exception as exc:
        report["checks"]["live_cert_badge_rpc"] = {"status": -1, "ok": False, "error": str(exc)}

    favs = {}
    for dom in ["nadeembadr.com", "www.nadeembadr.com", "nbra.in"]:
        sc, _, _ = safe_get(f"https://www.google.com/s2/favicons?domain={dom}&sz=64")
        favs[dom] = {"status": sc, "cached": sc == 200}
    report["checks"]["google_favicon_cache"] = favs

    sc_dc, _, _ = safe_get("https://api.datacite.org/dois/10.5281/zenodo.24861741")
    sc_dc2, _, _ = safe_get("https://api.datacite.org/dois/10.5281/zenodo.24876434")
    sc_oa_doi, _, _ = safe_get("https://api.openalex.org/works/https://doi.org/10.5281/zenodo.24861741")
    sc_oa_doi2, _, _ = safe_get("https://api.openalex.org/works/https://doi.org/10.5281/zenodo.24876434")
    sc_oa_orc, _, _ = safe_get("https://api.openalex.org/authors/https://orcid.org/0009-0005-5836-2631")
    wd = {}
    for q in ["Nadeem Badr", "نديم بدر", "NBrain"]:
        sc_w, txt_w, _ = safe_get(f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search={quote(q)}&language=en&format=json&limit=3")
        wd[q] = [x.get("id") for x in json.loads(txt_w).get("search", [])] if sc_w == 200 else []
    report["checks"]["knowledge_graphs"] = {
        "datacite_doi1_200": sc_dc == 200,
        "datacite_doi2_200": sc_dc2 == 200,
        "openalex_doi1_200": sc_oa_doi == 200,
        "openalex_doi2_200": sc_oa_doi2 == 200,
        "openalex_orcid_200": sc_oa_orc == 200,
        "wikidata_hits": wd,
    }

    if run_prompts:
        report["checks"]["unbranded_20_prompt_battery"] = run_unbranded_prompt_battery(limit=prompt_limit)

    stamp = datetime.date.today().isoformat()
    (OUT_DIR / f"geo_radar_{stamp}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "unbranded_20_prompts.json").write_text(json.dumps(UNBRANDED_PROMPTS, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="NBrain GEO & Knowledge Graph Telemetry Radar v2.0")
    ap.add_argument("--run-prompts", action="store_true", help="Run 20 unbranded Arabic/English buyer prompts via local $0 gem-gravity")
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args()
    rep = run_radar(run_prompts=args.run_prompts, prompt_limit=args.limit)
    live = rep["checks"]["live_urls"]
    ok_cnt = sum(1 for v in live.values() if v["ok"])
    failed = {k: v for k, v in live.items() if not v["ok"]}
    print(f"GEO_RADAR_V3_LIVE: {ok_cnt}/{len(live)} OK | failed={failed}")
    print("LIVE_MCP_RPC:", rep["checks"]["live_mcp_rpc"])
    print("GOOGLE_FAVICON_CACHE:", rep["checks"]["google_favicon_cache"])
    print("KNOWLEDGE_GRAPHS:", rep["checks"]["knowledge_graphs"])
    if failed or not rep["checks"]["live_mcp_rpc"]["ok"]:
        sys.exit(1)
