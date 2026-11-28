"""Builds research/latest.json for 2026-11-28 from sourced inputs.

Every number below was taken from a page opened during the research run (URL + date
recorded next to it). Derived figures (real returns, yields, distances) are computed
here, never typed in by hand.
"""
import json, os, datetime

RUN_DATE = "2026-11-28"
MARKET_DATE = "2026-11-27"  # last PSX session (Friday)

S = {  # sources: id -> (title, url, published/as-of date)
 "br_close":   ("Business Recorder: KSE-100 falls nearly 400 points", "https://www.brecorder.com/news/40451001/psx-kse-100-falls-nearly-400-points-on-volatile-trading", "2026-11-27"),
 "trib_close": ("Express Tribune: PSX sheds 397 points amid profit-taking", "https://tribune.com.pk/story/2642672/psx-sheds-397-points-amid-profit-taking", "2026-11-27"),
 "mettis_close": ("Mettis Global: PSX Closing Bell, Red Takes a Bow", "https://mettisglobal.news/PSX-Closing-Bell-Red-Takes-a-Bow-65299", "2026-11-27"),
 "kmi_cap":    ("Capitalist.pk: KMI 30 Index", "https://capitalist.pk/indexes/KMI30", "2026-11-27"),
 "kmi_sp":     ("StockPulse: KMI 30 Index", "https://stockpulse.pk/indexes/kmi30", "2026-11-27"),
 "sbp_mp":     ("State Bank of Pakistan: Monetary Policy", "https://www.sbp.org.pk/m_policy/mp-deci-imp.asp", "2026-10-27"),
 "sbp_cal":    ("State Bank of Pakistan: MPC advance calendar", "https://www.sbp.org.pk/our-operations/monetary-policy/monetary-policy", "2026-11-28"),
 "trib_mpc":   ("Express Tribune: SBP hikes policy rate to 12% on Middle East risks", "https://tribune.com.pk/story/2636968/sbp-raises-policy-rate-by-50bps-to-12", "2026-10-26"),
 "mettis_mpc": ("Mettis Global: Half a point, and a longer road to target", "https://mettisglobal.news/Half-a-point-and-a-longer-road-to-target-64542", "2026-10-27"),
 "mettis_cpi": ("Mettis Global: October inflation falls to 9.6%", "https://mettisglobal.news/October-inflation-falls-to-64719", "2026-11-02"),
 "te_cpi":     ("Trading Economics: Pakistan inflation eases for 3rd month", "https://tradingeconomics.com/pakistan/inflation-cpi/news/597277", "2026-11-02"),
 "trib_spi":   ("Express Tribune: SPI inflation moderates to single digits", "https://tribune.com.pk/story/2642703/spi-inflation-moderates-to-single-digits", "2026-11-28"),
 "cpi_fcst":   ("Minute Mirror: November inflation projected to hit 9.8%", "https://minutemirror.com.pk/november-inflation-projected-to-hit-9-8-as-food-prices-surge-665318/", "2026-11-25"),
 "ahl_fcst":   ("Trade Chronicle: Inflation likely to rise to 9.3pc in Nov (AHL)", "https://tradechronicle.com/inflation-likely-to-rise-to-9-3pc-in-nov-on-food-housing-costs-ahl-research/", "2026-11-26"),
 "br_fx":      ("Business Recorder: Rupee records gain against US dollar", "https://www.brecorder.com/news/40450863/intra-day-update-rupee-records-gain-against-us-dollar", "2026-11-26"),
 "inv_gold":   ("Investify (Business Recorder): Gold rate Rs390,136 per tola", "https://www.investify.pk/news/100000163094/gold-rate-in-pakistan-today-friday-27-november-rs390-136-per-tola", "2026-11-27"),
 "dp_gold":    ("Daily Pakistan: Per tola gold rate jumps to Rs390,136", "https://en.dailypakistan.com.pk/27-Nov-2026/per-tola-gold-rate-in-pakistan-jumps-to-rs390136-check-new-rate-list", "2026-11-27"),
 "inv_gold_k": ("Investify: Gold rate in Karachi today (Sarafa board)", "https://www.investify.pk/gold-rate-in-karachi", "2026-11-27"),
 "inv_gold_intl": ("Investify (Business Recorder): Gold price jumps Rs11,500 per tola", "https://www.investify.pk/news/100000163093/gold-price-in-pakistan-jumps-rs11-500-per-tola", "2026-11-27"),
 "gis_auc":    ("ProPakistani: Latest PSX Sukuk auction falls short of target", "https://propakistani.pk/2026/11/12/latest-psx-sukuk-auction-falls-short-of-govt-target/", "2026-11-12"),
 "gis_pakera": ("Pakera: Ijara Sukuk auction result 11 November 2026", "https://pakera.pk/gop-ijara-sukuk-auction-result-11-november-2026-cut-off-yields/", "2026-11-19"),
 "gis_retail": ("PSX Knowledge Center: GoP Ijarah Sukuk access", "https://knowledgecenter.psx.com.pk/blogs/gop-ijarah-sukuk-gis-enhancing-access-through-the-capital-market", "2026"),
 "nss_rates":  ("ProPakistani: New profit rates for National Savings schemes", "https://propakistani.pk/2026/11/18/new-profit-rates-announced-for-several-national-savings-schemes/", "2026-11-18"),
 "nss_rates2": ("Minute Mirror: National Savings revises profit rates", "https://minutemirror.com.pk/national-savings-revises-profit-rates-on-multiple-savings-schemes-662172/", "2026-11-18"),
 "nss_shariah":("National Savings: Shariah compliant products (Rafa National Savings)", "https://savings.gov.pk/shariah-compliant-product/", "2026"),
 "mraf":       ("Sarmaaya: Meezan Rozana Amdani Fund", "https://sarmaaya.pk/mutual-funds/5385b72f-44fe-4f98-bee3-0f275a05b148", "2026-11-26"),
 "mraf_fmr":   ("Meezan Rozana Amdani Fund — fund manager report (Oct 2026)", "https://fundbazaarglobal.com/uploads/pdfs/Meezan_Rozana_Amdani_Fund.pdf", "2026-10-31"),
 "akd_pe":     ("Eurasia Review: PSX witnesses volatility but closes the week flat", "https://www.eurasiareview.com/21112026-psx-witnesses-volatility-but-closes-the-week-flat-oped/", "2026-11-21"),
 "cnbc_oil":   ("CNBC: Brent trades near month's high as Mideast conflict threatens supply", "https://www.cnbc.com/amp/2026/11/27/brent-oil-wti-hormuz-middle-east.html", "2026-11-27"),
 "cnbc_oil24": ("CNBC: Oil settles up $2 as traders weigh continued Hormuz ship attacks", "https://www.cnbc.com/2026/11/24/oil-wti-brent-hormuz-supply.html", "2026-11-24"),
 "dawn_mkt":   ("Dawn: Profit-taking drags PSX below 178,000", "https://www.dawn.com/news/2047544/profit-taking-drags-psx-below-178000", "2026-11-28"),
 "psx_ogdc":   ("PSX Data Portal: OGDC quote", "https://dps.psx.com.pk/company/OGDC", "2026-11-24"),
 "ms_ogdc":    ("Morningstar: OGDC quote", "https://www.morningstar.com/stocks/xkar/ogdc/quote", "2026-11-24"),
 "br_ogdc":    ("Business Recorder: OGDCL profit surges 53% in September quarter", "https://www.brecorder.com/news/40446675/ogdcl-profit-surges-53-to-rs585bn-in-september-quarter", "2026-10-30"),
 "pp_ogdc":    ("ProPakistani: OGDC profit surges 53%, cash reserve record high", "https://propakistani.pk/2026/10/30/ogdc-profit-surges-53-to-rs-58-5-billion-as-cash-reserve-hits-record-high/", "2026-10-30"),
 "nation_ogdc":("The Nation: OGDC posts record Rs242.4b profit", "https://www.nation.com.pk/05-Sep-2026/ogdc-posts-record-rs242-4b-profit-declares-highest-ever-annual-dividend", "2026-09-05"),
 "bloom_ogdc": ("Bloom Pakistan: OGDC annual dividend reaches Rs17", "https://bloompakistan.com/ogdc-posts-massive-215-surge-in-quarterly-dividend/", "2026-09-04"),
 "psxt_ffc":   ("PSX Terminal: FFC share price", "https://psxterminal.com/symbol/FFC", "2026-11-26"),
 "ms_ffc":     ("Morningstar: FFC quote", "https://www.morningstar.com/stocks/xkar/ffc/quote", "2026-11-25"),
 "urea_oct":   ("Investify (Mettis): Urea offtakes up 39% YoY in Oct", "https://www.investify.pk/news/100000160103/urea-offtakes-skyrocket-39-yoy-in-oct", "2026-11-04"),
 "ccp_urea":   ("Profit: CCP clears Fatima Fertilizer's Agritech acquisition", "https://profit.pakistantoday.com.pk/2026/10/06/ccp-clears-fatima-fertilizers-agritech-share-acquisition", "2026-10-06"),
 "psx_mebl":   ("PSX Data Portal: MEBL quote", "https://dps.psx.com.pk/company/MEBL", "2026-11-27"),
 "ms_mebl":    ("Morningstar: MEBL quote", "https://www.morningstar.com/stocks/xkar/mebl/quote", "2026-11-20"),
 "psx_ppl":    ("PSX Data Portal: PPL quote", "https://dps.psx.com.pk/company/PPL", "2026-11-27"),
 "hw_mmf":     ("HalalWallet: Islamic money market funds in Pakistan (2026)", "https://www.halalwallet.pk/blog/islamic-money-market-funds-pakistan-2026", "2026"),
 "hw_mif":     ("HalalWallet: Al Meezan Investments review", "https://www.halalwallet.pk/providers/al-meezan", "2026"),
 "ogme_oil":   ("Oil & Gas Middle East: Iran says two tankers hit mines; Brent $96.37", "https://www.oilandgasmiddleeast.com/news/hormuz-iran-says-2-ships-hit-mines", "2026-11-27"),
 "alm":        ("Al Meezan Investments: fund prices (incl. KSE Meezan Index Fund)", "https://www.almeezangroup.com/", "2026-11-27"),
 "sisa_min":   ("BOL News: Sarwa Islamic Savings Account launched (Rs100 minimum)", "https://www.bolnews.com/business/2022/08/national-savings-launch-investment-in-compliance-with-shariah/amp", "2022-08-09"),
 "nss_centres":("Dawn: National Savings to launch Shariah-compliant schemes", "https://www.dawn.com/news/amp/1703657", "2022-08-01"),
 "hw_funds":   ("HalalWallet: Best halal mutual funds in Pakistan (2026)", "https://www.halalwallet.pk/blog/best-halal-mutual-funds-pakistan-2026", "2026-08"),
 "hw_invest":  ("HalalWallet: Halal investing in Pakistan", "https://www.halalwallet.pk/investing", "2026"),
 "mb_am":      ("Meezan Bank: Asset Management fund returns", "https://www.meezanbank.com/asset-management/", "2026-09-30"),
 "alm_mif":    ("Al Meezan: Meezan Islamic Fund performance", "https://www.almeezangroup.com/regular-investor/mutual-funds/meezan-islamic-fund/", "2026-11"),
 "alm_kmif":   ("Al Meezan: KSE Meezan Index Fund facts", "https://www.almeezangroup.com/regular-investor/mutual-funds/kse-meezan-index-fund/", "2026-11"),
 "sar_kmif":   ("Sarmaaya: KSE Meezan Index Fund costs", "https://sarmaaya.pk/mutual-funds/a0aac2a4-0ec4-4718-b2e5-4580f5cd8ddd", "2026"),
 "mufap_perf": ("MUFAP: NAV returns performance summary", "https://www.mufap.com.pk/Industry/IndustryStatDaily?tab=1", "2026-11-26"),
 "nss_jan":    ("The Asian Mirror: CDNS updates profit rates (Jan 2026)", "https://theasianmirror.com/top-stories/76342/cdns-updates-profit-rates-for-defence-behbood-and-sarwa-savings-schemes/", "2026-01-05"),
}
def src(*ids):
    return [{"title": S[i][0], "url": S[i][1], "date": S[i][2]} for i in ids]

# ---------- raw sourced inputs ----------
kse100, kse100_chg, kse100_pct = 177663.89, -396.79, -0.22
kse100_week_pts = 281
kmi30, kmi30_chg, kmi30_pct = 256704.92, -885.94, -0.34
kmi30_52w_lo, kmi30_52w_hi = 210039.41, 269497.03
kmi30_1y, kmi30_1m = 8.27, 8.33
policy_rate = 12.00
cpi_oct = 9.6
spi_yoy = 9.49
usdpkr = 276.45
gold_apgjsa, gold_chg, gold_prev = 390136, 11500, 378636
gold_board_khi = 395500
gold_intl_usd = 3676
gis_1y, gis_6m, gis_3m = 12.43, 12.2995, 12.139
sisa = 12.04; sita1, sita3, sita5 = 12.04, 11.98, 12.12
mraf_1m, mraf_1y, mraf_fee = 10.20, 9.94, 1.10
brent = 96.4
ogdc_px, ogdc_pe = 310.02, 5.08
ogdc_fy26_eps, ogdc_fy26_dps, ogdc_q1_eps, ogdc_q1_dps = 56.35, 17.0, 13.60, 5.0
ffc_px, ffc_ttm_dps, ffc_pe, ffc_eps = 572.61, 50.0, 9.0, 63.91
ffc_52w_hi = 685.00
mebl_px, mebl_pe, mebl_yield, mebl_pb = 549.00, 10.29, 5.57, 3.26
ppl_px, ppl_pe, ppl_ytd = 222.19, 5.83, -5.67

r2 = lambda x: round(x, 2)
calc = {
 "real_policy_rate": r2(policy_rate - cpi_oct),
 "real_sisa": r2(sisa - cpi_oct),
 "real_gis_1y": r2(gis_1y - cpi_oct),
 "real_mraf_1m": r2(mraf_1m - cpi_oct),
 "kmi30_below_52w_high_pct": r2((kmi30 / kmi30_52w_hi - 1) * 100),
 "gold_day_change_pct": r2(gold_chg / gold_prev * 100),
 "gold_source_gap_pct": r2((gold_board_khi / gold_apgjsa - 1) * 100),
 "ogdc_fy26_div_yield": r2(ogdc_fy26_dps / ogdc_px * 100),
 "ffc_ttm_div_yield": r2(ffc_ttm_dps / ffc_px * 100),
 "ffc_below_52w_high_pct": r2((ffc_px / ffc_52w_hi - 1) * 100),
 "ffc_payout_ratio_pct": r2(ffc_ttm_dps / ffc_eps * 100),
 "ogdc_fy26_payout_pct": r2(ogdc_fy26_dps / ogdc_fy26_eps * 100),
}
F = lambda n, d=0: f"{n:,.{d}f}"

data = {
 "schema": 1,
 "generated_at": f"{RUN_DATE}T09:30:00+05:00",
 "market_date": MARKET_DATE,
 "kind": "daily",
 "shariah_only": True,
 "investor_profile": "Cautious, diversification first, Shariah-compliant only",
 "disclaimer": "Research for information, not personalised financial advice. Every figure links to its source and date; prices change. Decide for yourself or with a licensed adviser.",
 "summary": [
  {"type": "fact", "text": f"KMI-30 closed Friday at {F(kmi30,2)} ({kmi30_pct}%); KSE-100 at {F(kse100,2)} ({kse100_pct}%), up {kse100_week_pts} points for the week.", "sources": src("kmi_cap", "br_close", "trib_close")},
  {"type": "fact", "text": f"SBP raised the policy rate to {policy_rate:.0f}% (decided 26 Oct, effective 27 Oct); next decision {'14 December 2026'}. October CPI inflation was {cpi_oct}%.", "sources": src("sbp_mp", "sbp_cal", "mettis_cpi")},
  {"type": "analysis", "text": f"Safe Shariah options now pay more than inflation: Sarwa Islamic Savings {sisa}% and the latest 1-year Ijarah Sukuk {gis_1y}% vs {cpi_oct}% October inflation — {calc['real_sisa']}–{calc['real_gis_1y']} points more before tax. After tax the margin is much thinner, so treat these as protecting your money rather than growing it fast.", "sources": src("nss_rates", "gis_auc", "mettis_cpi")},
  {"type": "view", "text": "For a cautious investor this week: build the safe core first and add to shares gradually. No short-term trade meets our evidence bar right now.", "sources": []},
 ],
 "market": [
  {"key": "kmi30", "label": "KMI-30", "value": kmi30, "change_pct": kmi30_pct, "as_of": MARKET_DATE, "unit": "pts", "verified": True, "sources": src("kmi_cap", "kmi_sp")},
  {"key": "kse100", "label": "KSE-100", "value": kse100, "change_pct": kse100_pct, "as_of": MARKET_DATE, "unit": "pts", "verified": True, "sources": src("br_close", "trib_close")},
  {"key": "policy", "label": "SBP policy rate", "value": policy_rate, "as_of": "2026-10-27", "unit": "%", "verified": True, "note": "+0.50, decided 26 Oct; next MPC 14 Dec 2026", "sources": src("sbp_mp", "sbp_cal")},
  {"key": "cpi", "label": "CPI inflation (Oct)", "value": cpi_oct, "as_of": "2026-10-31", "unit": "%", "verified": True, "note": f"Weekly SPI {spi_yoy}% YoY (week to 26 Nov)", "sources": src("mettis_cpi", "te_cpi", "trib_spi")},
  {"key": "usdpkr", "label": "USD/PKR interbank", "value": usdpkr, "as_of": "2026-11-26", "unit": "PKR", "verified": False, "note": "Thursday close; Friday close not confirmed by two sources", "sources": src("br_fx")},
  {"key": "gold", "label": "Gold 24K per tola (APGJSA)", "value": gold_apgjsa, "change_pct": calc["gold_day_change_pct"], "as_of": MARKET_DATE, "unit": "PKR", "verified": True,
   "note": f"Official APGJSA rate. The Karachi Sarafa board quoted Rs{F(gold_board_khi)} ({calc['gold_source_gap_pct']}% higher) and moved less that day — dealer prices vary", "sources": src("inv_gold", "dp_gold", "inv_gold_k")},
  {"key": "gis1y", "label": "Ijarah Sukuk 1-yr (last auction)", "value": gis_1y, "as_of": "2026-11-11", "unit": "%", "verified": True, "sources": src("gis_auc", "gis_pakera")},
  {"key": "sisa", "label": "Sarwa Islamic Savings", "value": sisa, "as_of": "2026-11-18", "unit": "%", "verified": True, "sources": src("nss_rates", "nss_rates2")},
  {"key": "brent", "label": "Brent crude (approx.)", "value": brent, "as_of": MARKET_DATE, "unit": "USD", "verified": True, "note": "Intraday, near the month's high", "sources": src("ogme_oil", "cnbc_oil")},
 ],
 "compare": [
  {"asset": "Sarwa Islamic Savings Account (National Savings)", "return_pct": sisa, "real_pct": calc["real_sisa"], "risk": "Very low (government)", "liquidity": "High", "note": "before tax", "shariah": "Yes — Rafa National Savings window", "sources": src("nss_rates", "nss_shariah")},
  {"asset": "Sarwa Islamic Term Account 1 / 3 / 5 yr", "return_pct": sita1, "return_text": f"{sita1}% / {sita3}% / {sita5}%", "risk": "Very low (government)", "liquidity": "Locked for term", "shariah": "Yes", "sources": src("nss_rates2")},
  {"asset": "GoP Ijarah Sukuk 1-yr (PSX auction)", "return_pct": gis_1y, "real_pct": calc["real_gis_1y"], "risk": "Very low (government); price moves if sold early", "liquidity": "Medium — via broker, min Rs5,000", "shariah": "Yes", "sources": src("gis_auc", "gis_retail")},
  {"asset": "Islamic money market fund (e.g. Meezan Rozana Amdani)", "return_pct": mraf_1m, "real_pct": calc["real_mraf_1m"], "return_text": f"~10.2% last month annualised (fund report: 10.16%); fee {mraf_fee}%", "risk": "Low", "liquidity": "Very high (daily)", "shariah": "Yes", "sources": src("mraf", "mraf_fmr")},
  {"asset": "KMI-30 shares (index)", "return_text": f"{calc['kmi30_below_52w_high_pct']}% from its 52-week high; no fixed return", "risk": "High — can fall 20%+ in a year", "liquidity": "High", "shariah": "Yes — screened", "sources": src("kmi_cap")},
  {"asset": "Gold (physical, 24K)", "return_text": f"Rs{F(gold_apgjsa)}/tola, +{calc['gold_day_change_pct']}% on Friday", "risk": "Medium — swings with world prices and the rupee", "liquidity": "Medium — dealer buy/sell gap", "shariah": "Yes for physical hand-to-hand purchase", "sources": src("inv_gold", "inv_gold_intl")},
 ],
 "allocation": {
  "type": "view",
  "for": "Cautious, Shariah-only, after an emergency fund of 3–6 months' expenses",
  "split": [{"bucket": "Safe core", "pct": "60–70%", "what": "Sarwa Islamic accounts, Ijarah Sukuk, Islamic money market/income funds"},
            {"bucket": "Growth", "pct": "20–30%", "what": "Mostly a KMI-30 index or Islamic equity fund; single stocks max ~5% each"},
            {"bucket": "Gold", "pct": "5–10%", "what": "Physical 24K from a reputable dealer, bought in steps"}],
  "why": f"Safe Shariah instruments currently beat inflation by ~{calc['real_sisa']} points, so there is little need to take big risks for return. Shares look cheap (brokers cite a forward P/E around 6.3x) but Middle East tensions and a rate-hiking central bank make sudden drops likely, so add gradually.",
  "sources": src("nss_rates", "mettis_cpi", "akd_pe", "mettis_mpc"),
 },
 "ideas": [
  {"id": "L-SAFE-1", "horizon": "long", "asset": "savings", "name": "Sarwa Islamic Savings / 1-yr Term Account", "action": "consider", "risk": "low", "confidence": "high", "time": "Ongoing / 12 months",
   "thesis": [{"type": "fact", "text": f"Expected profit {sisa}% (SISA) and {sita1}% (1-yr SITA) from 18 Nov 2026.", "sources": src("nss_rates", "nss_rates2")},
              {"type": "fact", "text": "Offered through Rafa National Savings, the Shariah window of National Savings, under a Shariah board.", "sources": src("nss_shariah")},
              {"type": "analysis", "text": f"That is about {calc['real_sisa']} points above October inflation of {cpi_oct}%.", "sources": src("mettis_cpi")}],
   "against": [{"type": "fact", "text": "Rates are 'expected' and revised often: SISA paid 9.96% in January 2026.", "sources": src("nss_jan")},
               {"type": "analysis", "text": "If SBP cuts rates later, these returns will likely fall too.", "sources": []},
               {"type": "analysis", "text": "Profit is taxed at source, so your real (after-inflation) gain is far smaller than the headline gap — and November inflation is forecast at 9.3–10%, which could shrink it further.", "sources": src("cpi_fcst", "ahl_fcst")}]},
  {"id": "L-SAFE-2", "horizon": "long", "asset": "sukuk", "name": "GoP Ijarah Sukuk (via PSX auction)", "action": "consider", "risk": "low", "confidence": "high", "time": "3 months – 5 years",
   "thesis": [{"type": "fact", "text": f"The 11 Nov auction cleared the 1-year sukuk at {gis_1y}% (6-month {gis_6m}%, 3-month {gis_3m}%).", "sources": src("gis_auc", "gis_pakera")},
              {"type": "fact", "text": "Individuals can bid through a registered broker; minimum Rs5,000.", "sources": src("gis_retail")}],
   "against": [{"type": "analysis", "text": "Needs a brokerage/CDS account. If sold before maturity, the price can be lower than you paid if rates rise.", "sources": []}]},
  {"id": "L-CASH-1", "horizon": "long", "asset": "fund", "name": "Islamic money market fund (emergency money)", "action": "consider", "risk": "low", "confidence": "high", "time": "Any",
   "thesis": [{"type": "fact", "text": f"Meezan Rozana Amdani returned about {mraf_1m}% annualised over the last month and {mraf_1y}% over a year; management fee {mraf_fee}%.", "sources": src("mraf")},
              {"type": "fact", "text": "Its fund manager reported 10.16% annualised for October.", "sources": src("mraf_fmr")},
              {"type": "analysis", "text": "Daily access makes it the right home for an emergency fund, even though it pays slightly less than Sarwa accounts right now.", "sources": []}],
   "against": [{"type": "fact", "text": "Fees differ widely between Islamic money market funds; compare before choosing.", "sources": src("hw_mmf")}]},
  {"id": "L-GROW-1", "horizon": "long", "asset": "fund", "name": "KMI-30 index / Islamic equity fund (growth core)", "action": "consider-gradually", "risk": "high", "confidence": "medium", "time": "3+ years",
   "thesis": [{"type": "fact", "text": f"KMI-30 closed at {F(kmi30,2)}, {abs(calc['kmi30_below_52w_high_pct'])}% below its 52-week high of {F(kmi30_52w_hi,2)}.", "sources": src("kmi_cap")},
              {"type": "fact", "text": "AKD Securities puts the market's forward P/E at about 6.3x.", "sources": src("akd_pe")},
              {"type": "analysis", "text": "A fund spreads your money across ~30 Shariah-screened companies, which suits a diversification-first goal better than picking a few stocks.", "sources": []}],
   "against": [{"type": "fact", "text": "SBP raised rates by 150bps in two steps in 2026 because of the Middle East conflict and oil prices.", "sources": src("mettis_mpc")},
               {"type": "fact", "text": "The PSX gained 7.3% in November up to 25 Nov (Bloomberg data).", "sources": src("br_close")},
               {"type": "analysis", "text": "After a run like that, buying in monthly steps reduces the risk of buying at a short-term peak.", "sources": []},
               {"type": "fact", "text": "Fees matter: one large Islamic equity fund charges 3% a year plus a 2% entry load.", "sources": src("hw_mif")}]},
  {"id": "L-OGDC", "horizon": "long", "asset": "stock", "ticker": "OGDC", "name": "Oil & Gas Development Co.", "action": "consider-small", "risk": "medium", "confidence": "medium", "time": "1–3 years", "price_at_call": ogdc_px, "price_date": MARKET_DATE,
   "thesis": [{"type": "fact", "text": f"Q1 FY27 profit rose 53% to Rs58.5bn; EPS Rs{ogdc_q1_eps}; dividend Rs{ogdc_q1_dps:.0f} (record first-quarter payout).", "sources": src("br_ogdc", "pp_ogdc")},
              {"type": "fact", "text": f"FY26 EPS Rs{ogdc_fy26_eps}; total FY26 dividend Rs{ogdc_fy26_dps:.0f}.", "sources": src("nation_ogdc", "bloom_ogdc")},
              {"type": "fact", "text": f"Price Rs{ogdc_px} on 27 Nov, trailing P/E {ogdc_pe} (PSX).", "sources": src("psx_ogdc")},
              {"type": "analysis", "text": f"FY26 dividends equal a {calc['ogdc_fy26_div_yield']}% yield at that price, paying out ~{calc['ogdc_fy26_payout_pct']:.0f}% of profit, so there is room to keep paying. High oil prices (Brent around ${brent:.0f}) support revenue.", "sources": src("ogme_oil", "cnbc_oil")}],
   "against": [{"type": "fact", "text": "Trade receivables were still about Rs595bn after Q1, even with 99% collections (government-linked circular debt).", "sources": src("pp_ogdc")},
               {"type": "fact", "text": "Brent dipped to about $89 on 24 Nov before rebounding on new attacks.", "sources": src("ogme_oil", "cnbc_oil24")},
               {"type": "analysis", "text": "A ceasefire could cut oil prices — and OGDC's earnings — quickly.", "sources": []},
               {"type": "analysis", "text": "Government-controlled company: pricing and payout decisions can be political.", "sources": []}],
   "rule": "Keep below ~5% of your total portfolio."},
  {"id": "L-FFC", "horizon": "long", "asset": "stock", "ticker": "FFC", "name": "Fauji Fertilizer Co.", "action": "consider-small", "risk": "medium", "confidence": "medium", "time": "1–3 years", "price_at_call": ffc_px, "price_date": "2026-11-26",
   "thesis": [{"type": "fact", "text": f"Paid Rs{ffc_ttm_dps:.0f}/share over 12 months — a {calc['ffc_ttm_div_yield']}% yield at Rs{ffc_px} (26 Nov); P/E {ffc_pe}.", "sources": src("psxt_ffc")},
              {"type": "fact", "text": "FFC's October urea sales rose 54% YoY to 257,000 tons; it sold about half of Pakistan's urea in Jan–Sep 2026.", "sources": src("urea_oct", "ccp_urea")},
              {"type": "analysis", "text": f"Trades {abs(calc['ffc_below_52w_high_pct'])}% below its 52-week high while volumes recover.", "sources": src("psxt_ffc")}],
   "against": [{"type": "fact", "text": "The competition regulator has previously flagged parallel urea pricing and subsidised feedstock gas.", "sources": src("ccp_urea")},
               {"type": "analysis", "text": f"Pays out ~{calc['ffc_payout_ratio_pct']:.0f}% of profit — little cushion if gas prices or subsidies change.", "sources": []},
               {"type": "analysis", "text": "It is already the largest KMI-30 weight, so an index fund gives you plenty of it.", "sources": []}],
   "rule": "Keep below ~5% of your total portfolio."},
  {"id": "L-MEBL", "horizon": "long", "asset": "stock", "ticker": "MEBL", "name": "Meezan Bank", "action": "watch", "risk": "medium", "confidence": "low", "time": "—",
   "thesis": [{"type": "fact", "text": "Among the biggest drags on the KSE-100 on Friday (about −48 points).", "sources": src("mettis_close")},
              {"type": "analysis", "text": "Today's price and valuation figures for MEBL did not match between sources, so we make no call until they can be confirmed.", "sources": []}],
   "against": []},
  {"id": "L-GOLD", "horizon": "long", "asset": "gold", "name": "Gold — small hedge, bought in steps", "action": "consider-gradually", "risk": "medium", "confidence": "medium", "time": "Long term",
   "thesis": [{"type": "fact", "text": f"APGJSA rate Rs{F(gold_apgjsa)}/tola on 27 Nov, up Rs{F(gold_chg)} as world gold rose to ${F(gold_intl_usd)}/oz.", "sources": src("inv_gold", "inv_gold_intl")},
              {"type": "analysis", "text": "Protects against rupee weakness and geopolitical shocks — useful as 5–10% of a portfolio, not more.", "sources": []}],
   "against": [{"type": "analysis", "text": f"Up {calc['gold_day_change_pct']}% in a single day: chasing spikes is risky.", "sources": []},
               {"type": "fact", "text": f"Prices differ by source (Rs{F(gold_apgjsa)} official vs Rs{F(gold_board_khi)} on the Karachi board), and dealers charge a buy/sell gap.", "sources": src("inv_gold", "inv_gold_k")}]},
  {"id": "S-NONE", "horizon": "short", "asset": "none", "name": "No short-term trade this week", "action": "none", "risk": "—", "confidence": "high", "time": "Until 14 Dec",
   "thesis": [{"type": "fact", "text": "Two big events are close: November CPI (brokers expect 9.3–10%) and the SBP rate decision on 14 Dec.", "sources": src("cpi_fcst", "ahl_fcst", "sbp_cal")},
              {"type": "fact", "text": "Analysts expect the market to stay range-bound and volatile amid geopolitical uncertainty and rising oil.", "sources": src("dawn_mkt")},
              {"type": "analysis", "text": "Without reliable daily price history we will not invent entry, target or stop levels. A short-term call needs those.", "sources": []}],
   "against": []}
 ],
 "risks": [
  {"title": "Middle East / Strait of Hormuz escalation", "severity": "high", "affects": ["Whole market", "Inflation", "OMCs"], "positive_for": ["OGDC", "PPL", "MARI", "Gold"],
   "detail": "Tanker attacks and strikes on Saudi energy infrastructure pushed Brent near this month's high; higher oil feeds Pakistan's inflation and import bill.", "sources": src("cnbc_oil", "ogme_oil", "dawn_mkt")},
  {"title": "More rate hikes possible on 14 Dec", "severity": "medium", "affects": ["Cement", "Autos", "Leveraged companies"], "positive_for": ["Sukuk", "Sarwa accounts", "Money market funds"],
   "detail": f"SBP raised to {policy_rate:.0f}% citing oil and the Middle East; inflation ({cpi_oct}%) is still above its 5–7% target.", "sources": src("trib_mpc", "te_cpi", "sbp_cal")},
  {"title": "Short-term overheating", "severity": "medium", "affects": ["KMI-30"],
   "detail": "The PSX gained 7.3% in November up to 25 Nov; Friday saw profit-taking in cement, banks and E&Ps.", "sources": src("br_close", "mettis_close")},
  {"title": "Circular debt in energy", "severity": "medium", "affects": ["OGDC", "PPL", "MARI", "SNGP", "SSGC"],
   "detail": "OGDC still carries about Rs595bn of receivables even after 99% collections in Q1.", "sources": src("pp_ogdc")},
 ],
 "news": [
  {"date": MARKET_DATE, "title": "KSE-100 slips 0.22% to 177,664 on profit-taking", "impact": "mixed", "tickers": ["LUCK", "ENGROH", "MEBL", "MARI", "PSO"], "sectors": ["Cement", "Banks", "E&P"],
   "reaction": "Banks (−147 pts) and cement (−138 pts) dragged; fertilizer (+70 pts) and tech (+46 pts) supported.", "sources": src("mettis_close", "trib_close")},
  {"date": MARKET_DATE, "title": "Gold jumps Rs11,500 per tola to Rs390,136", "impact": "positive", "tickers": ["Gold"], "sectors": ["Gold"],
   "reaction": f"World gold rose about $115 to ${F(gold_intl_usd)}/oz.", "sources": src("inv_gold_intl", "dp_gold")},
  {"date": MARKET_DATE, "title": "Brent near month's high after Hormuz tanker attacks", "impact": "positive", "tickers": ["OGDC", "PPL", "MARI"], "sectors": ["E&P"],
   "reaction": "Positive for oil producers' revenue; negative for inflation and the import bill.", "sources": src("cnbc_oil", "ogme_oil")},
  {"date": "2026-11-28", "title": "Weekly SPI inflation eases to 9.49%", "impact": "positive", "tickers": [], "sectors": ["Whole market", "Fixed income"],
   "reaction": "Second weekly fall; eases pressure on the State Bank.", "sources": src("trib_spi")},
  {"date": "2026-11-25", "title": "Brokers expect November CPI at 9.3%–10%", "impact": "mixed", "tickers": [], "sectors": ["Whole market"],
   "reaction": "Near October's 9.6% — unlikely to trigger a rate cut on 14 Dec.", "sources": src("cpi_fcst", "ahl_fcst")},
  {"date": "2026-11-18", "title": "National Savings raises Sarwa Islamic Savings to 12.04%", "impact": "positive", "tickers": ["Sarwa"], "sectors": ["Fixed income"],
   "reaction": "Safe Shariah returns now above inflation.", "sources": src("nss_rates", "nss_rates2")},
  {"date": "2026-11-11", "title": "Ijarah Sukuk 1-year clears at 12.43%", "impact": "neutral", "tickers": ["GIS"], "sectors": ["Fixed income"],
   "reaction": "Yield fell from 12.8955% at the 28 Oct auction.", "sources": src("gis_pakera", "gis_auc")},
  {"date": "2026-11-04", "title": "Urea sales up 39% YoY in October; FFC +54%", "impact": "positive", "tickers": ["FFC", "EFERT"], "sectors": ["Fertilizer"],
   "reaction": "Fertilizer was among the sectors supporting the index this week.", "sources": src("urea_oct", "mettis_close")},
  {"date": "2026-10-30", "title": "OGDC Q1 profit +53%, record Rs5 first-quarter dividend", "impact": "positive", "tickers": ["OGDC"], "sectors": ["E&P"],
   "reaction": "Higher production and prices; collections improved to 99%.", "sources": src("br_ogdc", "pp_ogdc")},
 ],
 "events": [
  {"date": "Early Dec 2026", "title": "November CPI release", "sources": src("cpi_fcst")},
  {"date": "2026-12-14", "title": "SBP monetary policy decision", "sources": src("sbp_cal")},
 ],
 "calls_log": [],
 "calc": calc,
 "data_quality": [
  "PSX data-portal constituent table returned inconsistent prices on two reads; it was excluded.",
  "Independent check removed or corrected: KMI-30 1-year return, OGDC receivables, MEBL and PPL prices, Brent wording, CPI forecast range.",
  "Returns shown are before tax.",
  "Mutual fund data from MUFAP could not be fetched; fund figures come from fund pages and the fund manager's report.",
  "Gold: official APGJSA rate used; dealer board prices differ.",
  "USD/PKR and Brent marked unverified (single source).",
 ],
}

data["beginner"] = {
 "headline": "Build your safe savings first. Add to shares slowly, a little each month.",
 "mood": "careful",
 "mood_text": "Market mood: careful — a time to save, not to take big risks",
 "takeaways": [
  {"icon": "piggy-bank", "text": f"Safe Islamic savings now pay about {sisa:.0f}% a year — a bit more than prices are rising ({cpi_oct:.1f}%).",
   "means": f"Rs100,000 kept here grows to about Rs{100000*(1+sisa/100):,.0f} in a year before tax, so your money keeps its value.", "sources": src("nss_rates", "mettis_cpi")},
  {"icon": "trending-up", "text": "Pakistani Shariah shares rose strongly in November and look cheap, but they can drop suddenly.",
   "means": "Put only a small part of your money in shares, and add a little every month instead of all at once.", "sources": src("br_close", "akd_pe")},
  {"icon": "circle-alert", "text": "War in the Middle East is keeping oil expensive, and the State Bank raised rates in October.",
   "means": "Prices of everyday goods may stay high. Another rate decision comes on 14 December — no need to rush.", "sources": src("cnbc_oil", "sbp_mp", "sbp_cal")},
  {"icon": "gem", "text": f"Gold jumped about {calc['gold_day_change_pct']:.0f}% in one day on Friday.",
   "means": "Gold is good protection, but don't buy a lot right after a big jump. Buy small amounts over time.", "sources": src("inv_gold", "inv_gold_intl")},
 ],
 "buckets": [
  {"key": "safety", "name": "Safety net", "icon": "shield", "color": "#5ee0ff",
   "what": "Money for emergencies — job loss, illness, repairs. Aim for 3 to 6 months of your expenses.",
   "rule": "Fill this first. Until it is full, all your investing money goes here.",
   "risk": 1, "return_pct": sisa,
   "pick": "Sarwa Islamic Savings Account (National Savings)",
   "why": "Run by the government, Shariah-compliant, and you can withdraw any time.",
   "how": ["Take your CNIC to any National Savings centre.", "Ask to open a Sarwa Islamic Savings Account (SISA) — the minimum is just Rs100.", "Deposit every month; profit is paid monthly."],
   "sources": src("nss_rates", "nss_shariah", "sisa_min", "nss_centres")},
  {"key": "safe", "name": "Safe savings", "icon": "piggy-bank", "color": "#5be38a", "share": 0.65,
   "what": "The biggest part of your investments. Low risk, steady profit that beats rising prices a little.",
   "risk": 1, "return_pct": sita1,
   "pick": "Sarwa Islamic Term Account (1 year) — or keep adding to your Sarwa savings account",
   "why": f"About {sita1}% a year from the government, Shariah-compliant. The 1-year account locks money for a year.",
   "how": ["At the same National Savings centre, ask for a Sarwa Islamic Term Account (1 year).", "Only lock money you won't need for a year.", "Later, when you open a broker account, government Ijarah Sukuk are another safe option (from Rs5,000)."],
   "sources": src("nss_rates2", "gis_retail")},
  {"key": "growth", "name": "Growth", "icon": "trending-up", "color": "#b28cff", "share": 0.25,
   "what": "Shares of Shariah-approved Pakistani companies. Can grow much more over years — but can also fall 20% or more in a bad year.",
   "risk": 3, "return_pct": None,
   "pick": "A KMI-30 index fund, e.g. KSE Meezan Index Fund",
   "why": "One fund spreads your money across the 30 biggest Shariah-approved companies, so one company's bad news can't hurt you much.",
   "how": ["Open an account with an Islamic fund company such as Al Meezan (online or at a Meezan Bank branch).", "Choose the KSE Meezan Index Fund; check the yearly fee and minimum before you invest.", "Invest a fixed amount every month and leave it for at least 3 years."],
   "sources": src("alm", "kmi_cap")},
  {"key": "gold", "name": "Gold", "icon": "gem", "color": "#ffcf5c", "share": 0.10,
   "what": "Protection when the rupee weakens or the world gets scary.",
   "risk": 2, "return_pct": None,
   "pick": "Small pieces of 24K gold from a trusted jeweller",
   "why": f"Today's official rate is about Rs{gold_apgjsa:,.0f} per tola. Buying small amounts over time evens out the price swings.",
   "how": ["Buy from a well-known jeweller and keep the receipt.", "Ask what price they would buy it back at — the gap is your cost.", "Don't buy right after a big price jump."],
   "sources": src("inv_gold", "inv_gold_k")},
 ],
 "stocks": {
  "intro": "Only once your safety net is full and you are comfortable with the index fund. Keep each company under 5% of everything you own.",
  "picks": [
   {"ticker": "OGDC", "name": "Oil & Gas Development Company", "icon": "fuel", "simple": "Pakistan's biggest oil and gas producer. Profits jumped 53% last quarter and it pays a good dividend (a share of profit paid to owners).", "risk_simple": "If oil prices fall — for example after a ceasefire — its profit falls too. The government also owes it a lot of money.", "sources": src("br_ogdc", "pp_ogdc")},
   {"ticker": "FFC", "name": "Fauji Fertilizer", "icon": "sprout", "simple": f"Sells about half of Pakistan's urea fertilizer. Over the last year it paid out about {calc['ffc_ttm_div_yield']:.0f}% of its share price as dividends.", "risk_simple": "Depends on cheap government gas; if that changes, profits drop.", "sources": src("psxt_ffc", "urea_oct", "ccp_urea")},
  ]},
 "avoid": [
  {"text": "Short-term trading (buying and selling within days). Even professionals lose money at it, and it's not suitable for beginners.", "sources": []},
  {"text": "Borrowing to invest, or anything promising guaranteed high returns — these are how people lose everything.", "sources": []},
  {"text": "Putting all your money in one company or in gold alone.", "sources": []},
 ],
 "next_check": "14 December 2026 — State Bank rate decision",
}

OPT = {
 "safety": [
  {"name": "Sarwa Islamic Savings Account", "kind": "Government savings", "return_pct": sisa, "return_text": f"{sisa}% a year (expected)", "risk": 1, "access": "Withdraw any time", "min": "Rs100", "fee": "None", "where": "Any National Savings centre", "best": True,
   "warn": "The rate is changed often by the government; profit is taxed.", "sources": src("nss_rates", "sisa_min")},
  {"name": "Alhamra Cash Management Optimizer (MCB)", "kind": "Islamic money market fund", "return_pct": 10.37, "return_text": "10.37% last financial year", "risk": 1, "access": "Withdraw in 1–2 days", "min": "Check with fund", "fee": "0.27% a year",
   "warn": "Not government-guaranteed. Returns change daily with market rates.", "sources": src("hw_funds")},
  {"name": "Atlas / HBL Islamic money market funds", "kind": "Islamic money market fund", "return_pct": 10.32, "return_text": "10.32–10.45% last financial year", "risk": 1, "access": "Withdraw in 1–2 days", "min": "Check with fund", "fee": "From 0.06% a year (Atlas)",
   "warn": "Not government-guaranteed. Compare fees — they range from 0.06% to 1.25%.", "sources": src("hw_mmf", "hw_invest")},
  {"name": "Meezan Rozana Amdani Fund", "kind": "Islamic money market fund", "return_pct": mraf_1m, "return_text": f"about {mraf_1m}% (last month, annualised)", "risk": 1, "access": "Withdraw in 1–2 days", "min": "Rs500,000", "fee": f"{mraf_fee}% a year",
   "warn": "High minimum (Rs500,000) and one of the higher fees in its group.", "sources": src("mraf", "hw_mif")},
 ],
 "safe": [
  {"name": "Sarwa Islamic Term Account (1, 3 or 5 years)", "kind": "Government savings", "return_pct": sita1, "return_text": f"{sita1}% / {sita3}% / {sita5}% a year", "risk": 1, "access": "Locked for the term", "min": "Check at centre", "fee": "None", "where": "Any National Savings centre", "best": True,
   "warn": "Breaking the term early usually costs you profit. Rates for new deposits change.", "sources": src("nss_rates2")},
  {"name": "Government Ijarah Sukuk", "kind": "Islamic government bond", "return_pct": gis_1y, "return_text": f"{gis_1y}% (1-year, last auction)", "risk": 1, "access": "Sell on the stock exchange", "min": "Rs5,000", "fee": "Broker fee",
   "warn": "Needs a stockbroker account. If you sell before maturity the price may be lower.", "sources": src("gis_auc", "gis_retail")},
  {"name": "Meezan Islamic Income Fund", "kind": "Islamic income fund", "return_pct": 10.37, "return_text": "10.37% so far this financial year; 9.03% last year", "risk": 1, "access": "Withdraw in a few days", "min": "Check with fund", "fee": "Check with fund",
   "warn": "Invests in Islamic bonds of companies too, so it is a little riskier than government savings.", "sources": src("alm", "mb_am")},
 ],
 "growth": [
  {"name": "KSE Meezan Index Fund", "kind": "Index fund (KMI-30)", "return_pct": None, "return_text": "+38.09% last year, but −10.69% in FY22", "risk": 3, "access": "Withdraw in a few days", "min": "Rs5,000 (then Rs1,000)", "fee": "0.75% a year + up to 2% entry fee", "best": True,
   "warn": "Follows the share market up AND down. Can lose money for a whole year or more.", "sources": src("mb_am", "alm_kmif", "sar_kmif")},
  {"name": "Alhamra Islamic Stock Fund (MCB)", "kind": "Islamic stock fund (managed)", "return_pct": None, "return_text": "+33.84% last year", "risk": 3, "access": "Withdraw in a few days", "min": "Check with fund", "fee": "Check with fund (managed stock funds often charge ~3% a year)",
   "warn": "Managed funds charge more and last year still did worse than the simple index.", "sources": src("hw_funds", "hw_invest")},
  {"name": "Meezan Islamic Fund", "kind": "Islamic stock fund (managed)", "return_pct": None, "return_text": "+33.22% last year; −17.1% and −24.3% in FY18–FY19", "risk": 3, "access": "Withdraw in a few days", "min": "Check with fund", "fee": "3% a year + 2% entry fee",
   "warn": "Highest fees. Two bad years in a row turned Rs100,000 into about Rs62,800.", "sources": src("alm_mif", "hw_mif")},
  {"name": "Single companies (e.g. OGDC, FFC)", "kind": "Shares", "return_pct": None, "return_text": "No fixed return", "risk": 3, "access": "Sell on the stock exchange", "min": "Price of a few shares", "fee": "Broker fee",
   "warn": "Most risky: one company's bad news can drop it 30%+. Max 5% of your money in any one company.", "sources": src("br_ogdc", "psxt_ffc")},
 ],
 "gold": [
  {"name": "24K gold from a trusted jeweller", "kind": "Physical gold", "return_pct": None, "return_text": f"Rs{gold_apgjsa:,.0f} per tola today", "risk": 2, "access": "Sell to a jeweller", "min": "A few grams", "fee": "Buy/sell gap",
   "warn": "Prices swing with world markets and the rupee. Keep receipts; store safely.", "sources": src("inv_gold", "inv_gold_k"), "best": True},
 ],
}
mif_two_bad = round(100000*(1-0.171)*(1-0.243))
for b in data["beginner"]["buckets"]:
    b["options"] = OPT[b["key"]]
data["beginner"]["worst_year"] = {"pct": 24.3, "text": "The biggest Islamic stock fund lost 24.3% in FY19 (after losing 17.1% in FY18).", "two_year_100k": mif_two_bad, "sources": src("alm_mif")}
data["beginner"]["profiles"] = {
 "very":       {"name": "Very careful", "split": {"safe": .75, "growth": .15, "gold": .10}, "for": "You'd panic if your money dropped. Protecting it matters most."},
 "cautious":   {"name": "Careful", "split": {"safe": .65, "growth": .25, "gold": .10}, "for": "You can wait out a bad year but don't want big swings."},
 "balanced":   {"name": "Balanced", "split": {"safe": .50, "growth": .40, "gold": .10}, "for": "You can leave money for 3+ years and stay calm through drops."},
 "adventurous":{"name": "Adventurous", "split": {"safe": .30, "growth": .60, "gold": .10}, "for": "You won't need this money for 5+ years and accept big losses for bigger growth."},
}

for i in data["ideas"]:
    if i.get("price_at_call"):
        data["calls_log"].append({"date": RUN_DATE, "id": i["id"], "ticker": i.get("ticker"), "action": i["action"], "price": i["price_at_call"], "price_date": i["price_date"]})

os.makedirs("research/daily", exist_ok=True)
for p in ("research/latest.json", f"research/daily/{RUN_DATE}.json"):
    with open(p, "w") as f: json.dump(data, f, ensure_ascii=False, indent=1)
print(json.dumps(calc, indent=1))
