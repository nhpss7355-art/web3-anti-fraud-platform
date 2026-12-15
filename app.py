import streamlit as st
import streamlit.components.v1 as components
import random
import sqlite3
import os
import re
import html
from urllib.parse import urlparse
from datetime import datetime

# 頁面配置
st.set_page_config(
    page_title="數位資產素養與社群防詐平台",
    page_icon="🛡️",
    layout="wide"
)

# ==========================================
# 🎨 全局生動活潑 CSS 視覺設計（字體放大 + 圓角漸層 + 懸浮動效）
# ==========================================
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
        font-size: 17px !important;
    }

    p, li, label, .stMarkdown, .stText, div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li {
        font-size: 17.5px !important;
        line-height: 1.72 !important;
        overflow-wrap: break-word !important;
    }

    h1 {
        font-size: 2.35rem !important;
    }
    h2, .stHeading h2 {
        font-size: 1.85rem !important;
    }
    h3, .stHeading h3 {
        font-size: 1.45rem !important;
    }

    section[data-testid="stSidebar"] * {
        font-size: 16.5px !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        font-size: 1.4rem !important;
    }

    input, textarea, div[data-baseweb="select"] > div {
        border-radius: 14px !important;
        font-size: 16.5px !important;
    }

    div[data-testid="stAlert"] {
        border-radius: 18px !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25) !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease !important;
        overflow-wrap: break-word !important;
    }
    div[data-testid="stAlert"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 28px rgba(99, 102, 241, 0.25) !important;
    }

    .stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(90deg, #6366f1 0%, #ec4899 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 0.65rem 1.35rem !important;
        font-size: 16.5px !important;
        font-weight: 700 !important;
        letter-spacing: 0.4px !important;
        box-shadow: 0 6px 20px rgba(236, 72, 153, 0.35) !important;
        transition: all 0.25s ease !important;
    }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        transform: scale(1.03) translateY(-2px) !important;
        box-shadow: 0 10px 26px rgba(99, 102, 241, 0.55) !important;
    }

    div[data-testid="stForm"] {
        border-radius: 22px !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        background: rgba(30, 41, 59, 0.65) !important;
        backdrop-filter: blur(10px);
        padding: 1.6rem !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #1e1b4b 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    .hero-banner {
        background: linear-gradient(120deg, #312e81 0%, #6d28d9 50%, #be185d 100%);
        padding: 30px 34px;
        border-radius: 24px;
        box-shadow: 0 14px 36px rgba(109, 40, 217, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.18);
        margin-bottom: 22px;
    }
    .hero-title {
        font-size: 2.35rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0 0 10px 0;
        text-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }
    .hero-sub {
        font-size: 1.2rem;
        color: #e0e7ff;
        margin: 0 0 16px 0;
    }
    .hero-tag {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        backdrop-filter: blur(6px);
        padding: 8px 16px;
        border-radius: 999px;
        font-size: 1.02rem;
        color: #fff;
        font-weight: 600;
    }

    .stat-card {
        background: rgba(30, 41, 59, 0.72);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 20px;
        padding: 20px 24px;
        text-align: center;
        box-shadow: 0 8px 24px rgba(0,0,0,0.25);
        transition: transform 0.25s ease;
    }
    .stat-card:hover {
        transform: translateY(-4px);
    }
    .stat-label {
        font-size: 1.05rem;
        color: #cbd5e1;
        margin-bottom: 8px;
    }
    .stat-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: #ffffff;
    }

    .stage-header-card {
        background: linear-gradient(135deg, rgba(49, 46, 129, 0.85) 0%, rgba(30, 41, 59, 0.9) 100%);
        border: 1px solid rgba(129, 140, 248, 0.45);
        border-radius: 20px;
        padding: 18px 22px;
        margin: 14px 0 18px 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .stage-badge {
        display: inline-block;
        background: rgba(99, 102, 241, 0.35);
        border: 1px solid rgba(165, 180, 252, 0.45);
        color: #e0e7ff;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.95rem;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .stage-title {
        font-size: 1.38rem;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 6px;
    }
    .stage-desc {
        font-size: 1.05rem;
        color: #cbd5e1;
        line-height: 1.65;
    }
</style>
""", unsafe_allow_html=True)

DB_PATH = "anti_scam.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def render_quiz_win_effect(stage_num: int, unit_title: str, praise_msg: str):
    """
    答對隨堂測驗時跳出的情緒價值通關特效卡。
    """
    s_num = html.escape(str(stage_num))
    u_title = html.escape(unit_title)
    praise = html.escape(praise_msg)

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ margin: 0; padding: 8px 4px; background: transparent; color: #fff; overflow: hidden; }}

        @keyframes winBounce {{
            0% {{ opacity: 0; transform: scale(0.6) translateY(16px); }}
            55% {{ opacity: 1; transform: scale(1.04) translateY(-3px); }}
            80% {{ transform: scale(0.99) translateY(0px); }}
            100% {{ opacity: 1; transform: scale(1) translateY(0px); }}
        }}

        @keyframes haloExpand {{
            0% {{ transform: scale(0.94); opacity: 0.9; }}
            100% {{ transform: scale(1.22); opacity: 0; }}
        }}

        @keyframes trophyBob {{
            0%, 100% {{ transform: translateY(0px) rotate(-4deg); }}
            50% {{ transform: translateY(-6px) rotate(5deg); }}
        }}

        .win-wrap {{
            position: relative;
            animation: winBounce 0.6s cubic-bezier(0.22, 1.3, 0.36, 1) forwards;
        }}

        .win-halo {{
            position: absolute;
            inset: -5px;
            border-radius: 24px;
            border: 3px solid rgba(52, 211, 153, 0.85);
            animation: haloExpand 0.95s ease-out forwards;
            pointer-events: none;
        }}

        .win-card {{
            background: linear-gradient(135deg, #065f46 0%, #059669 55%, #0d9488 100%);
            border: 2px solid rgba(167, 243, 208, 0.7);
            border-radius: 22px;
            padding: 18px 22px;
            box-shadow: 0 12px 30px rgba(16, 185, 129, 0.38);
        }}

        .win-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 8px;
        }}

        .win-pill {{
            background: rgba(0, 0, 0, 0.25);
            padding: 4px 13px;
            border-radius: 999px;
            font-size: 14px;
            font-weight: 700;
            color: #ecfdf5;
        }}

        .coin-pill {{
            background: linear-gradient(90deg, #f59e0b, #fbbf24);
            color: #1e293b;
            padding: 4px 14px;
            border-radius: 999px;
            font-size: 14.5px;
            font-weight: 800;
            box-shadow: 0 4px 12px rgba(251, 191, 36, 0.45);
        }}

        .win-body {{
            display: flex;
            align-items: center;
            gap: 14px;
        }}

        .trophy {{
            font-size: 40px;
            line-height: 1;
            animation: trophyBob 1.5s ease-in-out infinite;
        }}

        .win-title {{
            font-size: 20px;
            font-weight: 800;
            margin-bottom: 4px;
        }}

        .win-sub {{
            font-size: 15.5px;
            color: #ecfdf5;
            line-height: 1.5;
        }}
    </style>
    </head>
    <body>
        <div class="win-wrap">
            <div class="win-halo"></div>
            <div class="win-card">
                <div class="win-top">
                    <span class="win-pill">🛡️ 第 {s_num} 關防禦達成・{u_title}</span>
                    <span class="coin-pill">⭐ 榮譽入帳 +50 Coins</span>
                </div>
                <div class="win-body">
                    <div class="trophy">🏆</div>
                    <div>
                        <div class="win-title">太帥了！你成功守住數位資產防線！</div>
                        <div class="win-sub">{praise}</div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    components.html(html_code, height=165)


def render_cookie_popup_effect(card: dict, draw_seq: int):
    tier = html.escape(card["tier"])
    buff = html.escape(card["buff"])
    title = html.escape(card["title"])
    desc = html.escape(card["desc"])
    icon = html.escape(card["icon"])
    grad = card["grad"]
    glow = card["glow"]

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ margin: 0; padding: 10px 6px; background: transparent; color: #fff; overflow: hidden; }}

        @keyframes cookiePop {{
            0% {{
                opacity: 0;
                transform: scale(0.45) rotate(-8deg);
                filter: brightness(2.2);
            }}
            55% {{
                opacity: 1;
                transform: scale(1.06) rotate(2deg);
                filter: brightness(1.35);
            }}
            80% {{
                transform: scale(0.98) rotate(-1deg);
            }}
            100% {{
                opacity: 1;
                transform: scale(1) rotate(0deg);
                filter: brightness(1);
            }}
        }}

        @keyframes pulseRing {{
            0% {{ transform: scale(0.9); opacity: 0.85; }}
            100% {{ transform: scale(1.35); opacity: 0; }}
        }}

        @keyframes shineSweep {{
            0% {{ left: -120%; }}
            60%, 100% {{ left: 160%; }}
        }}

        @keyframes floatIcon {{
            0%, 100% {{ transform: translateY(0px) scale(1); }}
            50% {{ transform: translateY(-6px) scale(1.12); }}
        }}

        .stage {{
            position: relative;
            animation: cookiePop 0.65s cubic-bezier(0.22, 1.35, 0.36, 1) forwards;
        }}

        .burst-ring {{
            position: absolute;
            inset: -6px;
            border-radius: 28px;
            border: 3px solid {glow};
            animation: pulseRing 0.9s ease-out forwards;
            pointer-events: none;
        }}

        .card {{
            position: relative;
            overflow: hidden;
            background: {grad};
            border-radius: 24px;
            padding: 24px 26px;
            border: 2px solid rgba(255,255,255,0.45);
            box-shadow: 0 14px 36px {glow};
        }}

        .shine {{
            position: absolute;
            top: 0;
            left: -120%;
            width: 60%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.38), transparent);
            transform: skewX(-22deg);
            animation: shineSweep 2.2s ease-in-out infinite;
            pointer-events: none;
        }}

        .top-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 12px;
        }}

        .badge {{
            background: rgba(0, 0, 0, 0.32);
            padding: 6px 15px;
            border-radius: 999px;
            font-size: 15px;
            font-weight: 700;
            letter-spacing: 0.4px;
        }}

        .crack-tag {{
            background: rgba(255, 255, 255, 0.24);
            padding: 5px 14px;
            border-radius: 999px;
            font-size: 14px;
            font-weight: 700;
        }}

        .main-line {{
            display: flex;
            align-items: center;
            gap: 16px;
            margin: 10px 0 14px 0;
        }}

        .big-icon {{
            font-size: 48px;
            line-height: 1;
            animation: floatIcon 1.8s ease-in-out infinite;
            filter: drop-shadow(0 4px 10px rgba(0,0,0,0.25));
        }}

        .title {{
            font-size: 24px;
            font-weight: 800;
            text-shadow: 0 2px 8px rgba(0,0,0,0.25);
        }}

        .desc {{
            background: rgba(255, 255, 255, 0.16);
            backdrop-filter: blur(4px);
            padding: 14px 18px;
            border-radius: 15px;
            font-size: 16.5px;
            line-height: 1.65;
        }}
    </style>
    </head>
    <body>
        <div class="stage" id="box-{draw_seq}">
            <div class="burst-ring"></div>
            <div class="card">
                <div class="shine"></div>
                <div class="top-row">
                    <span class="badge">{tier} ｜ {buff}</span>
                    <span class="crack-tag">🥠 喀滋！餅乾開箱 #{draw_seq}</span>
                </div>
                <div class="main-line">
                    <div class="big-icon">{icon}</div>
                    <div class="title">{title}</div>
                </div>
                <div class="desc">📜 <b>防詐錦囊：</b>{desc}</div>
            </div>
        </div>
    </body>
    </html>
    """
    components.html(html_code, height=255)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS wall_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            comment TEXT NOT NULL,
            risk TEXT NOT NULL,
            reporter TEXT NOT NULL,
            image_path TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()

    c.execute("SELECT COUNT(*) FROM wall_posts")
    count = c.fetchone()[0]
    if count == 0:
        default_posts = [
            (
                "https://www.lbank.com/bonus/center?icode=66I9H",
                "這是 LBank 官方合法行銷活動連結，經系統審核為安全白名單。\n\n"
                "**[網站用途介紹]** 這是加密貨幣交易所／Web3 平台官方網域（`lbank.com`），通常用於數位資產交易、平台活動或獎勵中心服務。\n"
                "**[系統分析摘要]** 領域：🪙 加密貨幣 / Web3 領域｜主網域：`lbank.com`\n"
                "**[分析依據]** 命中加密貨幣／區塊鏈常見平台網域（lbank.com），推廣或活動連結仍須核對是否為官方網域。",
                "🟢 低風險 / 初步結構正常 (風險指數: 5/100)",
                "Student-32808",
                None,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ),
            (
                "https://fake-uniswap-rewards.com",
                "假冒 Uniswap 官方發放空投獎勵，要求 Permit 授權，點擊後錢包資產全數被清空！\n\n"
                "**[網站用途介紹]** 這是疑似仿冒知名平台（uniswap）的外部網頁，常偽裝成空投領獎或官方驗證入口，實際上可能是用來誘導簽署惡意授權合約的釣魚網站。\n"
                "**[系統分析摘要]** 領域：🪙 加密貨幣 / Web3 領域｜主網域：`fake-uniswap-rewards.com`\n"
                "**[分析依據]** 非官方主網域卻包含知名金融／交易平台名稱（uniswap）；網址包含高風險誘餌詞彙（reward）；留言出現釣魚話術線索（空投、permit）。",
                "🔴 高風險釣魚 / 詐騙預警 (風險指數: 95/100)",
                "Student-88219",
                None,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        ]
        c.executemany("""
            INSERT INTO wall_posts (url, comment, risk, reporter, image_path, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, default_posts)
        conn.commit()
    conn.close()


def add_wall_post(url: str, comment: str, risk: str, reporter: str, image_path: str | None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO wall_posts (url, comment, risk, reporter, image_path, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (url, comment, risk, reporter, image_path, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_wall_posts():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM wall_posts ORDER BY id DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def normalize_url(raw_url: str) -> str:
    u = raw_url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", u):
        u = "https://" + u
    return u


def extract_registered_domain(hostname: str) -> str:
    host = hostname.lower().strip(".")
    if not host:
        return ""
    parts = host.split(".")
    if len(parts) < 2:
        return host
    common_second_level = {"com", "co", "org", "net", "gov", "edu", "ac"}
    if len(parts) >= 3 and parts[-2] in common_second_level and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def describe_site_purpose(
    hostname: str,
    reg_domain: str,
    full_url: str,
    is_gov: bool,
    is_edu: bool,
    is_shortener: bool,
    in_tw_stock: bool,
    in_us_stock: bool,
    in_crypto: bool,
    in_shopping: bool,
    in_social: bool,
    hit_brands: list[str]
) -> str:
    """
    根據網域與結構特徵，用白話文介紹「這個網址是什麼用途的網站」。
    """
    url_lower = full_url.lower()

    if "findbiz.nat.gov.tw" in hostname:
        return "這是經濟部商業發展署『商工登記公示資料查詢服務』官方頁面，用途是查詢台灣公司行號、統編與商業登記狀態，常用於核實投資公司或機構是否合法立案。"
    if is_gov:
        return f"這是政府官方機關或公共服務網站（`{reg_domain}`），通常用於政策公告、行政申辦或官方資料查證，民眾常藉此核實機構真偽。"
    if is_edu:
        return f"這是大專院校或學術教育機構網站（`{reg_domain}`），用於教學研究、校園行政或教育資源發布。"
    if is_shortener:
        return f"這是第三方短網址跳轉服務（`{reg_domain}`），用途是把原本較長的網址縮短方便傳送，但無法從網址外觀直接看出最終會連去哪個網站。"
    if hit_brands:
        return (
            f"這是包含知名平台字樣（{', '.join(hit_brands)}）但非官方主網域的外部頁面（`{reg_domain}`），"
            f"常見於活動導流頁，但也高度可能是偽裝成官方客服、空投領獎或投資登入頁的釣魚網站。"
        )
    if in_tw_stock:
        return f"這是台灣證券、銀行或金融投資相關官方／合規網站（`{reg_domain}`），主要提供台股行情、公開資訊查詢、金融業務或證券交易服務。"
    if in_us_stock:
        return f"這是美股市場、海外券商或國際財經資訊網站（`{reg_domain}`），主要提供美股與 ETF 報價、金融監管查詢或海外投資交易服務。"
    if in_crypto:
        return f"這是加密貨幣交易所、區塊鏈瀏覽器或 Web3 工具官方網站（`{reg_domain}`），用於數位資產交易、鏈上交易紀錄查詢或錢包生態服務。"
    if in_shopping:
        return f"這是網路購物或電商拍賣平台連結（`{reg_domain}`），用途為商品瀏覽與線上交易；若由陌生人私訊傳送，需留意『假賣場、假客服解除分期』陷阱。"
    if in_social:
        return f"這是社群媒體或即時通訊平台連結（`{reg_domain}`），常用於分享貼文、影片或邀請加入社群群組；投資類群組連結需特別防範假老師帶單詐騙。"
    if any(k in url_lower for k in ["airdrop", "claim", "wallet", "mint", "swap", "usdt", "btc", "eth"]):
        return f"這是一個與數位資產、空投領取或錢包互動相關的外部網頁（`{reg_domain}`），主要用途為 Web3 互動或代幣領取，連接錢包簽署前務必確認來源可信。"
    if any(k in url_lower for k in ["stock", "invest", "trade", "forex", "fund", "etf", "vip"]):
        return f"這是一個與金融理財、股票投資或交易資訊相關的外部網頁（`{reg_domain}`），若標榜高報酬或內線帶單，需高度警惕假投資詐騙。"

    return f"這是一般公開網頁或資訊入口連結（主網域：`{reg_domain}`），可能為企業官網、資訊文章或活動頁面，在輸入帳號密碼、個資或連接錢包前建議先核對來源。"


def analyze_url_comprehensive(raw_url: str, comment: str = "") -> dict:
    full_url = normalize_url(raw_url)
    parsed = urlparse(full_url)
    hostname = (parsed.hostname or "").lower()
    path_and_query = f"{parsed.path}?{parsed.query}".lower()
    reg_domain = extract_registered_domain(hostname)
    comment_lower = (comment or "").lower()

    tw_stock_trusted = {
        "twse.com.tw", "tpex.org.tw", "mops.twse.com.tw", "tdcc.com.tw",
        "yuanta.com", "esunbank.com", "ctbcbank.com", "fubon.com",
        "cathaybk.com.tw", "sinopack.com", "kgi.com.tw", "capital.com.tw",
        "masterlink.com.tw", "taishinbank.com.tw", "goodinfo.tw", "cnyes.com",
        "wantgoo.com", "cmoney.tw"
    }
    us_stock_trusted = {
        "sec.gov", "nasdaq.com", "nyse.com", "investor.gov", "finra.org",
        "interactivebrokers.com", "charles-schwab.com", "schwab.com",
        "fidelity.com", "robinhood.com", "webull.com", "firstrade.com",
        "finance.yahoo.com", "marketwatch.com", "seekingalpha.com", "investopedia.com"
    }
    crypto_trusted = {
        "lbank.com", "binance.com", "okx.com", "bybit.com", "coinbase.com",
        "kraken.com", "etherscan.io", "bscscan.com", "polygonscan.com",
        "arbiscan.io", "uniswap.org", "metamask.io", "coinmarketcap.com", "coingecko.com"
    }
    shopping_trusted = {
        "shopee.tw", "momoshop.com.tw", "pchome.com.tw", "books.com.tw",
        "ruten.com.tw", "yahoo.com", "amazon.com", "coupang.com"
    }
    social_trusted = {
        "youtube.com", "youtu.be", "facebook.com", "instagram.com",
        "threads.net", "line.me", "discord.com", "discord.gg", "x.com", "twitter.com", "t.me"
    }

    is_gov = hostname.endswith(".gov.tw") or hostname.endswith(".gov")
    is_edu = hostname.endswith(".edu.tw") or hostname.endswith(".edu")
    shortener_domains = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "reurl.cc", "pse.is", "is.gd", "ow.ly"}
    is_shortener = reg_domain in shortener_domains

    in_tw_stock = reg_domain in tw_stock_trusted
    in_us_stock = reg_domain in us_stock_trusted
    in_crypto = reg_domain in crypto_trusted
    in_shopping = reg_domain in shopping_trusted
    in_social = reg_domain in social_trusted

    domain_category = "🌐 一般網站 / 綜合連結"
    if is_gov:
        domain_category = "🏛️ 政府機關 / 官方查詢網站"
    elif is_edu:
        domain_category = "🎓 學術教育機構網站"
    elif is_shortener:
        domain_category = "🔗 短網址跳轉服務"
    elif in_tw_stock or any(k in full_url.lower() for k in ["twse", "tpex", "stock", "台股", "證券", "期貨", "投信", "權證"]):
        domain_category = "📈 台股 / 證券金融領域"
    elif in_us_stock or any(k in full_url.lower() for k in ["nasdaq", "nyse", "sec.gov", "us-stock", "美股", "etf"]):
        domain_category = "🇺🇸 美股 / 海外投資領域"
    elif in_crypto or any(k in full_url.lower() for k in ["usdt", "btc", "eth", "wallet", "defi", "airdrop", "swap", "nft", "crypto", "幣安", "錢包"]):
        domain_category = "🪙 加密貨幣 / Web3 領域"
    elif in_shopping:
        domain_category = "🛒 電商購物 / 拍賣平台"
    elif in_social:
        domain_category = "💬 社群媒體 / 通訊平台"

    score = 10
    reasons = []

    if is_gov:
        score -= 10
        reasons.append(f"命中政府官方網域（{reg_domain}），屬官方查證或公共服務網站。")
    elif is_edu:
        score -= 8
        reasons.append(f"命中學術教育網域（{reg_domain}），屬學校或教育機構官方站台。")
    elif in_tw_stock:
        score -= 10
        reasons.append(f"命中台股／證券常見合法網域（{reg_domain}），請仍留意是否為仿冒子網域或非官方導流頁。")
    elif in_us_stock:
        score -= 10
        reasons.append(f"命中美股／金融常見合法網域（{reg_domain}），請確認是否為官方主站。")
    elif in_crypto:
        score -= 5
        reasons.append(f"命中加密貨幣／區塊鏈常見平台網域（{reg_domain}），推廣或活動連結仍須核對是否為官方網域。")
    elif in_shopping:
        score -= 5
        reasons.append(f"命中常見電商購物平台網域（{reg_domain}），若為賣家私訊提供之結帳頁仍須確認網址拼字。")
    elif in_social:
        reasons.append(f"命中常見社群／通訊平台網域（{reg_domain}），社群貼文或群組邀請本身不代表背書，須留意內容話術。")

    if not hostname or "." not in hostname:
        score += 40
        reasons.append("網址主機名稱格式不完整或缺少頂級網域（TLD）。")

    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", hostname):
        score += 45
        reasons.append("直接使用 IP 位址而非網域名稱，釣魚或惡意跳轉風險較高。")

    if "xn--" in hostname:
        score += 45
        reasons.append("偵測到 Punycode（xn--）國際化網域編碼，常見於視覺相似字元仿冒（同形異義字釣魚）。")

    all_trusted = tw_stock_trusted | us_stock_trusted | crypto_trusted | shopping_trusted | social_trusted
    hyphen_count = hostname.count("-")
    if hyphen_count >= 2:
        score += 25
        reasons.append(f"網域包含多個連字號（共 {hyphen_count} 個 '-'），常見於仿冒品牌或假冒活動網域。")
    elif hyphen_count == 1 and reg_domain not in all_trusted and not is_gov:
        score += 12
        reasons.append("網域包含連字號 '-'，建議核對是否為刻意拼湊的仿冒網域。")

    if len(hostname) >= 32:
        score += 15
        reasons.append("網域名稱過長，可能夾帶多餘字詞混淆視聽。")

    high_risk_tlds = (".xyz", ".top", ".click", ".vip", ".loan", ".gq", ".tk", ".ml", ".ga", ".cf", ".shop", ".live", ".icu", ".cyou")
    if is_shortener:
        score += 25
        reasons.append(f"使用短網址服務（{reg_domain}），實際最終跳轉網址被隱藏，點擊前宜謹慎。")
    elif any(hostname.endswith(tld) for tld in high_risk_tlds):
        score += 25
        reasons.append("使用較常見於促銷、免洗或高風險活動的網域後綴。")

    brand_impersonation_terms = [
        "uniswap", "metamask", "binance", "okx", "bybit", "coinbase", "trustwallet",
        "yuanta", "fubon", "cathay", "esun", "ctbc", "kgi", "sinopac", "twse",
        "schwab", "fidelity", "robinhood", "interactivebrokers", "nasdaq", "shopee", "momo"
    ]
    hit_brands = []
    if reg_domain not in all_trusted and not is_gov:
        hit_brands = [b for b in brand_impersonation_terms if b in hostname]
        if hit_brands:
            score += 35
            reasons.append(f"非官方主網域卻包含知名金融／交易平台名稱（{', '.join(hit_brands)}），高度疑似仿冒釣魚網域。")

    suspicious_url_keywords = [
        "airdrop", "claim", "free-crypto", "connect-wallet", "verify-account",
        "wallet-fix", "reward", "bonus", "vip-stock", "insider", "ipo-alloc",
        "login-verify", "seed", "mnemonic", "private-key", "unlock"
    ]
    hit_url_kw = [kw for kw in suspicious_url_keywords if kw in full_url.lower()]
    if hit_url_kw:
        score += min(35, 15 * len(hit_url_kw))
        reasons.append(f"網址或參數包含高風險誘餌／驗證詞彙（{', '.join(hit_url_kw)}）。")

    scam_comment_patterns = [
        ("保證獲利", 20), ("穩賺", 20), ("零風險", 20), ("內線", 25),
        ("飆股", 20), ("明牌", 18), ("帶單", 25), ("老師", 15),
        ("群組", 12), ("line", 10), ("空投", 15), ("助記詞", 35),
        ("私鑰", 35), ("無限授權", 30), ("permit", 20), ("抽籤中籤", 20),
        ("代操", 25), ("入金", 18), ("出金困難", 30), ("凍結", 25)
    ]
    hit_comment_kw = []
    for phrase, pts_add in scam_comment_patterns:
        if phrase in comment_lower or phrase in path_and_query:
            score += pts_add
            hit_comment_kw.append(phrase)
    if hit_comment_kw:
        reasons.append(f"留言或連結語意出現常見投資／釣魚話術線索（{', '.join(hit_comment_kw)}）。")

    score = max(0, min(100, score))

    if score >= 65:
        badge = f"🔴 高風險釣魚 / 詐騙預警 (風險指數: {score}/100)"
        level_label = "高風險"
    elif score >= 35:
        badge = f"🟡 中度疑慮 / 需謹慎查證 (風險指數: {score}/100)"
        level_label = "中度疑慮"
    else:
        badge = f"🟢 低風險 / 初步結構正常 (風險指數: {score}/100)"
        level_label = "低風險"

    if not reasons:
        reasons.append("未發現明顯高風險網域特徵或詐騙話術，但仍建議透過官方管道再次確認。")

    purpose_intro = describe_site_purpose(
        hostname=hostname,
        reg_domain=reg_domain or "未知網域",
        full_url=full_url,
        is_gov=is_gov,
        is_edu=is_edu,
        is_shortener=is_shortener,
        in_tw_stock=in_tw_stock,
        in_us_stock=in_us_stock,
        in_crypto=in_crypto,
        in_shopping=in_shopping,
        in_social=in_social,
        hit_brands=hit_brands
    )

    return {
        "normalized_url": full_url,
        "reg_domain": reg_domain or "未知網域",
        "category": domain_category,
        "purpose_intro": purpose_intro,
        "score": score,
        "badge": badge,
        "level_label": level_label,
        "reasons": reasons
    }


init_db()

if 'user_id' not in st.session_state:
    st.session_state.user_id = f"Student-{random.randint(10000, 99999)}"
if 'user_points' not in st.session_state:
    st.session_state.user_points = 0

if 'cookie_count' not in st.session_state:
    st.session_state.cookie_count = 0
if 'cookie_history' not in st.session_state:
    st.session_state.cookie_history = []
if 'latest_cookie' not in st.session_state:
    st.session_state.latest_cookie = None

if 'completed_units' not in st.session_state:
    st.session_state.completed_units = []
if 'current_unit_idx' not in st.session_state:
    st.session_state.current_unit_idx = 0
if 'just_passed_unit' not in st.session_state:
    st.session_state.just_passed_unit = None
if 'last_url_analysis' not in st.session_state:
    st.session_state.last_url_analysis = None

# 頂部 Hero 漸層主視覺橫幅
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">🛡️ 數位資產素養與社群防詐推廣平台</div>
    <div class="hero-sub">結合短影音微學習、台美股與加密貨幣多維度識詐引擎之新興互動生態系</div>
    <div class="hero-tag">🎓 115學年度元培醫事科技大學資管系畢業專題 ｜ 指導老師：杜建志 ｜ 組員：林俊磊、吳品毅、林建愷、楊杰斯</div>
</div>
""", unsafe_allow_html=True)

pts = st.session_state.user_points
if pts >= 400:
    level_str = "🏆 資安防禦專家 (Lv.4)"
    rank_str = "全國排名 Top 5% (校內排名前 3名)"
elif pts >= 250:
    level_str = "🥈 資安進階防護生 (Lv.3)"
    rank_str = "全國排名 Top 18% (校內排名前 12名)"
elif pts >= 100:
    level_str = "🥉 資安防護新手 (Lv.2)"
    rank_str = "全國排名 Top 45% (持續累積防護經驗)"
else:
    level_str = "🌱 資安見習生 (Lv.1)"
    rank_str = "剛加入平台，快透過微學習測驗、通報網址或幸運餅乾賺取積分！"

col_s1, col_s2, col_s3 = st.columns(3)
with col_s1:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">👤 當前登入訪客編號</div>
        <div class="stat-value">{st.session_state.user_id}</div>
    </div>
    """, unsafe_allow_html=True)
with col_s2:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">⭐ 平台學習積分 (Coins)</div>
        <div class="stat-value" style="color: #fbbf24;">{st.session_state.user_points} 點</div>
    </div>
    """, unsafe_allow_html=True)
with col_s3:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">🛡️ 資安素養防禦等級</div>
        <div class="stat-value" style="color: #34d399;">{level_str}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
with st.expander("📊 【點我展開】查看詳細資安防禦等級、同儕排名與積分賺取攻略"):
    st.markdown(f"""
    * **訪客專屬代號**：`{st.session_state.user_id}`
    * **累積學習積分**：`{st.session_state.user_points} 點 Coins`
    * **當前資安素養階級**：`{level_str}`
    * **即時同儕防禦排名**：`{rank_str}`
    * **積分獲取攻略**：完成短影音隨堂測驗（`+50 點`/單元）、提交防詐網址審核通報（`+100 點`/次）、開啟幸運餅乾盲盒（`+30 點`/次）
    """)

st.markdown("---")

st.sidebar.title("🧭 探索平台功能")
menu = st.sidebar.radio("請選擇互動專區：", [
    "🏠 專題核心與數位資產素養總覽",
    "🎬 短影音微學習專區",
    "🔍 防詐網址審核與留言牆",
    "🥠 幸運餅乾盲盒開箱",
    "👥 團隊成員與 WBS 分工"
])

# 1. 核心總覽
if menu == "🏠 專題核心與數位資產素養總覽":
    st.header("🏠 新興數位資產素養平台設計與教育核心總覽")
    st.write("""
    本專題針對大專院校學生與青年世代，打造兼具**「數位資產素養教育」**、**「短影音微學習」**與**「社群同儕防詐互助」**的 Web3 資安教育生態系。
    """)
    
    st.markdown("---")
    st.subheader("📖 深度專論：現代青年如何使用新興數位資產與建立素養？")
    st.write("""
    在 Web3、區塊鏈與去中心化金融（DeFi）迅速發展的時代，現代青年世代參與和使用新興數位資產的模式已高度多樣化：
    * **多元應用參與**：青年族群普遍透過加密貨幣與穩定幣（如 USDT）進行跨境理財、參與 NFT 數位收藏品鑄造、體驗去中心化金融（DeFi）質押挖礦，或透過 Discord / Telegram 參與各類社群空投（Airdrop）活動。
    * **資安自主與風險**：個人享有完全自主管理資產的權利（Self-Sovereignty），但這也伴隨著絕對的個人資安責任。在傳統集中式金融（CeFi）中，如銀行帳戶遭盜領可透過客服凍結；但在區塊鏈上，交易一旦透過私鑰簽章送出即**絕對不可逆（Irreversibility）**。
    
    因此，本專題將「數位資產素養」深化拆解為以下三大核心防禦構面：
    """)
    
    col_d1, col_d2, col_d3 = st.columns(3)
    with col_d1:
        st.info("🧠 **1. 技術認知構面 (Technical)**\n\n* **核心內涵**：理解區塊鏈底層心智模型、公私鑰加密原理。\n* **防禦重點**：明確區分冷熱錢包管理差異，牢記「助記詞/私鑰絕對不上雲端」之鐵律。")
    with col_d2:
        st.warning("🛡️ **2. 風險防護構面 (Protection)**\n\n* **核心內涵**：落實零信任（Zero Trust）原則。\n* **防禦重點**：識別釣魚網站（Punycode 網域偽造）、假空投誘餌與 Permit2 無限授權合約陷阱。")
    with col_d3:
        st.success("🤝 **3. 資訊審核構面 (Verification)**\n\n* **核心內涵**：運用群眾智慧與同儕審查（Peer Verification）。\n* **防禦重點**：透過白名單與鏈上數據交叉核查，聯手建構去中心化防詐警報網。")

    st.markdown("---")
    st.subheader("🌟 平台四大核心互動模組架構")
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.markdown("### 🎬 模組一：直立式短影音微學習")
        st.info("參考刑事警察局與網紅合製之《30秒虛擬貨幣詐騙out！》概念，將複雜區塊鏈資安拆解為短影音，搭配闖關式隨堂測驗與防刷分機制。")
        st.markdown("### 🔍 模組二：社群防詐網址智慧審核牆")
        st.warning("支援台股、美股、加密貨幣、政府查證與各類連結的多維度風險分析，自動介紹網站用途並說明風險依據。")
    with col_c2:
        st.markdown("### 🥠 模組三：Web3 幸運餅乾盲盒開箱")
        st.info("結合抽卡開箱動效與盲盒機制，每位訪客每日享有 3 次抽獎機會，獲得專屬防禦護身符卡片與積分獎勵。")
        st.markdown("### 👥 模組四：動態訪客身分與積分排位")
        st.warning("系統自動隨機生成專屬訪客代號，並根據累積積分動態計算資安防禦素養等級與同儕排位。")

# 2. 短影音學習（關卡按鈕列 + 答對出現情緒價值動畫卡與「前往下一題」按鈕）
elif menu == "🎬 短影音微學習專區":
    st.header("🎬 直立式短影音微學習與隨堂測驗專區")
    st.write("參考國家打詐政策與刑事局《30秒虛擬貨幣詐騙out！》宣導精神，完成每關短影音學習與隨堂測驗即可領取 **+50 Coins** 並解鎖下一關！")

    units_data = [
        {
            "key": "unit_1",
            "short_label": "單元 1",
            "title": "30秒虛擬貨幣詐騙out！(刑事局聯名宣導)",
            "concept": "內政部警政署刑事警察局與專業自媒體合作之 30 秒快節奏識詐短片，教您一眼識破虛擬貨幣假投資陷阱。",
            "praise": "你對『穩賺不賠、保證獲利』群組零妥協，防詐雷達滿格！",
            "video": "https://www.youtube.com/watch?v=kl5fjC2mrPE",
            "q_title": "隨堂考：根據 30 秒防詐短片與宣導，遇到宣稱『保證獲利、穩賺不賠』的虛擬貨幣投資群組，您應該？",
            "options": [
                "立刻投入小額資金試試看",
                "100% 是詐騙，應立即退出並封鎖檢舉",
                "把錢轉給群組管理員幫操作"
            ],
            "correct": "100% 是詐騙，應立即退出並封鎖檢舉"
        },
        {
            "key": "unit_2",
            "short_label": "單元 2",
            "title": "助記詞絕對不上雲端！",
            "concept": "私鑰與助記詞代表資產的完全控制權，絕對不可截圖存於手機相簿、LINE 記事本或任何雲端硬碟！",
            "praise": "助記詞不上雲端是最高鐵律，你的錢包金庫安全穩固！",
            "video": None,
            "q_title": "隨堂考：如果朋友私訊跟你要助記詞幫忙解鎖錢包，你應該怎麼做？",
            "options": [
                "直接把助記詞截圖傳給他",
                "絕對不交出，助記詞等於資產所有權",
                "先轉 0.1 ETH 給他驗證"
            ],
            "correct": "絕對不交出，助記詞等於資產所有權"
        },
        {
            "key": "unit_3",
            "short_label": "單元 3",
            "title": "識別 Discord 假官方空投",
            "concept": "陌生管理員私訊通知中獎或免費空投，99% 都是誘騙連接錢包並簽署惡意釣魚合約的陷阱！",
            "praise": "面對假空投誘惑不心動、不盲點，釣魚駭客拿你沒轍！",
            "video": None,
            "q_title": "隨堂考：在 Discord 收到陌生管理員私訊說你中了免費 NFT 空投，點擊連結即可領取，你應該？",
            "options": [
                "立刻點擊連結登入錢包領取",
                "不理會並檢舉，因為極高機率是釣魚合約",
                "把自己的 Discord 密碼告訴他"
            ],
            "correct": "不理會並檢舉，因為極高機率是釣魚合約"
        },
        {
            "key": "unit_4",
            "short_label": "單元 4",
            "title": "小心 Permit2 無限授權合約",
            "concept": "簽署鏈上授權前務必看清授權額度與對象，避免一鍵「無限授權（Unlimited Approval）」讓駭客轉走全部代幣。",
            "praise": "懂得控管授權額度就是資安高手的日常，資產安全再加分！",
            "video": None,
            "q_title": "隨堂考：與不知名去中心化合約互動時，彈出無限授權請求，正確做法是？",
            "options": [
                "直接盲簽確認",
                "使用工具自訂修改為剛好需要的授權額度或拒絕",
                "把電腦重開機"
            ],
            "correct": "使用工具自訂修改為剛好需要的授權額度或拒絕"
        },
        {
            "key": "unit_5",
            "short_label": "單元 5",
            "title": "私鑰保管與硬體錢包安全",
            "concept": "大額數位資產建議搭配離線硬體冷錢包管理，助記詞應以實體紙本或金屬板抄寫並妥善保存。",
            "praise": "實體離線保存觀念滿分，你已經具備進階數位資產防禦力！",
            "video": None,
            "q_title": "隨堂考：以下哪種方式存放私鑰或助記詞最安全？",
            "options": [
                "用筆抄在實體紙張上並妥善鎖在保險箱",
                "用手機拍照存在雲端相簿",
                "發到自己的 LINE 記事本"
            ],
            "correct": "用筆抄在實體紙張上並妥善鎖在保險箱"
        }
    ]

    st.markdown("### 🗺️ 闖關單元地圖（點擊可自由切換關卡）")
    nav_cols = st.columns(len(units_data))
    for i, u in enumerate(units_data):
        is_done = u["key"] in st.session_state.completed_units
        is_curr = (i == st.session_state.current_unit_idx)
        prefix = "✅" if is_done else ("▶" if is_curr else "🎯")
        btn_label = f"{prefix} {u['short_label']}"
        with nav_cols[i]:
            if st.button(btn_label, key=f"nav_unit_{i}", use_container_width=True):
                st.session_state.current_unit_idx = i
                st.session_state.just_passed_unit = None
                st.rerun()

    st.markdown("---")

    col_v1, col_v2 = st.columns([1.3, 0.7])
    with col_v1:
        curr_idx = st.session_state.current_unit_idx
        curr_unit = units_data[curr_idx]
        u_key = curr_unit["key"]

        st.markdown(f"""
        <div class="stage-header-card">
            <div class="stage-badge">📌 第 {curr_idx + 1} 關 / 共 {len(units_data)} 關</div>
            <div class="stage-title">{curr_unit['title']}</div>
            <div class="stage-desc">💡 <b>核心資安觀念：</b>{curr_unit['concept']}</div>
        </div>
        """, unsafe_allow_html=True)

        if curr_unit["video"]:
            st.video(curr_unit["video"])

        if u_key in st.session_state.completed_units:
            if st.session_state.just_passed_unit == u_key:
                render_quiz_win_effect(curr_idx + 1, curr_unit["title"], curr_unit["praise"])
            else:
                st.success(f"✅ **【本關測驗已通關】** {curr_unit['praise']}")

            if curr_idx < len(units_data) - 1:
                next_unit = units_data[curr_idx + 1]
                if st.button(
                    f"➡️ 前往下一題（第 {curr_idx + 2} 關：{next_unit['title']}）",
                    key=f"next_btn_{u_key}",
                    use_container_width=True
                ):
                    st.session_state.current_unit_idx = curr_idx + 1
                    st.session_state.just_passed_unit = None
                    st.rerun()
            else:
                st.info("🏆 **太棒了！您已經完成全部 5 個單元的微學習闖關！** 可以前往「防詐網址審核與留言牆」或「幸運餅乾盲盒開箱」繼續體驗。")
        else:
            st.markdown(f"#### 📝 {curr_unit['q_title']}")
            user_choice = st.radio("請選擇您的答案：", curr_unit["options"], key=f"radio_{u_key}")

            if st.button("🚀 提交答案（答對賺取 +50 Coins）", key=f"submit_{u_key}"):
                if user_choice == curr_unit["correct"]:
                    st.session_state.user_points += 50
                    st.session_state.completed_units.append(u_key)
                    st.session_state.just_passed_unit = u_key
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ **差一點就對了！** 再看一眼上方的核心資安觀念，你一定可以守住防線！")

    with col_v2:
        st.markdown("### 📊 闖關進度儀表板")
        completed_count = len(st.session_state.completed_units)
        st.metric(label="🏆 已解鎖通關單元數", value=f"{completed_count} / {len(units_data)} 單元")
        st.progress(completed_count / len(units_data))

        st.info(
            "🧠 **微學習與防刷分機制**：\n\n"
            "• **循序漸進闖關**：每關答對後會跳出通關榮耀動畫與「前往下一題」按鈕，帶您一關接一關破關。\n\n"
            "• **防刷分保護**：已通關單元會自動鎖定積分發放，不可重複刷分，確保學習紀錄真實有效。"
        )

# 3. 防詐動態牆（新增：自動辨識網站用途並白話介紹）
elif menu == "🔍 防詐網址審核與留言牆":
    st.header("🔍 社群防詐網址審核與實況截圖留言牆")
    st.write("支援**台股、美股、加密貨幣、政府查詢、購物／社群與各類連結**！輸入網址後，系統會先介紹**「這是什麼用途的網站」**，再拆解風險指數與判斷依據。")

    with st.expander("ℹ️ 查看大範圍審核涵蓋項目與指標說明"):
        st.markdown("""
        * **自動辨識與用途介紹**：能辨識政府機關（`.gov.tw`）、台股／證券金融、美股／海外券商、加密貨幣／Web3、電商購物、社群平台、短網址或疑似仿冒釣魚網站，並用白話文說明該網站的常見用途。
        * **多維度風險拆解**：
          1. **網域與註冊主機**：辨識主網域、Punycode（`xn--`）、多連字號、IP 位址或短網址跳轉。
          2. **仿冒品牌與路徑關鍵字**：偵測非官方網域卻含知名平台名稱，或網址帶有誘導領取／驗證字詞。
          3. **留言語意線索**：比對「保證獲利、穩賺、內線、飆股、帶單、助記詞、無限授權」等高風險話術。
        """)

    with st.form("report_form", clear_on_submit=True):
        st.subheader("🚨 提交新網址審核與留言通報")
        input_url = st.text_input(
            "輸入要審核的網址 (URL)：",
            placeholder="例如：https://findbiz.nat.gov.tw/fts/company/03559500 或 https://fake-uniswap-airdrop.com"
        )
        input_comment = st.text_area(
            "防詐心得留言 / 現場狀況說明：",
            placeholder="例如：群組老師傳連結說台股飆股內線、美股保證獲利，或想查詢這間公司是否合法..."
        )
        uploaded_file = st.file_uploader("上傳詐騙現場截圖 (選填，支援 PNG/JPG)：", type=["png", "jpg", "jpeg"])

        submitted = st.form_submit_button("🤖 執行多維度網址審核並發布貼文 (賺取 +100 積分)")

        if submitted:
            clean_url = input_url.strip()
            clean_comment = input_comment.strip()

            if len(clean_url) < 4:
                st.error("⚠️ 請輸入有效的完整網址（至少 4 個字元）！")
            else:
                analysis = analyze_url_comprehensive(clean_url, clean_comment)
                auto_risk = analysis["badge"]

                saved_image_path = None
                if uploaded_file is not None:
                    ext = os.path.splitext(uploaded_file.name)[1].lower()
                    if ext not in [".png", ".jpg", ".jpeg"]:
                        ext = ".png"
                    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}{ext}"
                    saved_image_path = os.path.join(UPLOAD_DIR, filename)
                    with open(saved_image_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                detail_comment = (
                    f"{clean_comment if clean_comment else '無額外留言說明。'}\n\n"
                    f"**[網站用途介紹]** {analysis['purpose_intro']}\n\n"
                    f"**[系統分析摘要]** 領域：{analysis['category']}｜主網域：`{analysis['reg_domain']}`\n\n"
                    f"**[判斷依據與建議]** " + "；".join(analysis["reasons"])
                )

                add_wall_post(
                    url=analysis["normalized_url"],
                    comment=detail_comment,
                    risk=auto_risk,
                    reporter=st.session_state.user_id,
                    image_path=saved_image_path
                )
                st.session_state.user_points += 100
                st.session_state.last_url_analysis = analysis
                st.rerun()

    # 提交後在上方顯示一張即時白話解說卡，讓使用者馬上看懂這個網址是什麼
    if st.session_state.last_url_analysis:
        res = st.session_state.last_url_analysis
        st.success(
            f"✅ **最新審核完成（+100 Coins 已入帳）！**\n\n"
            f"• **判斷結果**：{res['badge']}\n\n"
            f"• **這是什麼網站（用途介紹）**：{res['purpose_intro']}\n\n"
            f"• **領域分類與主網域**：{res['category']}（`{res['reg_domain']}`）\n\n"
            f"• **判斷依據**：" + "；".join(res["reasons"])
        )

    st.markdown("---")
    st.subheader("🔥 全校防詐動態與審核通報牆（完整公開列表）")
    wall_posts = get_wall_posts()
    st.write(f"當前共有 **{len(wall_posts)}** 筆通報與審核紀錄：")

    for idx, post in enumerate(wall_posts, 1):
        risk_badge = post.get('risk', '⚠️ 需注意')
        reporter_id = post.get('reporter', '匿名學生')
        comment_text = post.get('comment', '')
        img_path = post.get('image_path', None)
        created_at = post.get('created_at', '')

        st.markdown(f"### 📌 通報紀錄 #{idx} ({reporter_id}) — {created_at}")
        if "高風險" in risk_badge:
            st.error(f"**審核結果狀態：** {risk_badge}\n\n**檢測網址：** `{post['url']}`")
        elif "低風險" in risk_badge or "合法" in risk_badge:
            st.success(f"**審核結果狀態：** {risk_badge}\n\n**檢測網址：** `{post['url']}`")
        else:
            st.warning(f"**審核結果狀態：** {risk_badge}\n\n**檢測網址：** `{post['url']}`")

        st.markdown(f"💬 **使用者留言與分析說明**：\n> {comment_text.replace(chr(10), chr(10) + '> ')}")
        if img_path and os.path.exists(img_path):
            st.image(img_path, caption=f"通報人 {reporter_id} 上傳的現場截圖佐證", use_container_width=True)
        st.markdown("---")

# 4. 幸運餅乾（一抽即跳出動態特效版）
elif menu == "🥠 幸運餅乾盲盒開箱":
    st.header("🥠 Lucky Cookie - 資安幸運餅乾盲盒開箱")
    st.write("按下去那一刻直接彈出護身符光效卡片！每位訪客每日享有 **3 次** 開箱機會，每次可得 **+30 Coins**。")

    col_g1, col_g2 = st.columns([1.3, 0.7])
    with col_g1:
        remaining = 3 - st.session_state.cookie_count
        st.markdown(f"### 🎁 盲盒抽卡台（今日剩餘開箱次數：`{remaining} / 3` 次）")

        if remaining > 0:
            if st.button("🥠✨ 咬開幸運餅乾！（一抽即開箱 +30 Coins）"):
                fortunes = [
                    {
                        "tier": "SSR 傳說金卡 ★★★★★",
                        "icon": "🌟",
                        "grad": "linear-gradient(135deg, #b45309 0%, #f59e0b 55%, #ea580c 100%)",
                        "glow": "rgba(245, 158, 11, 0.55)",
                        "title": "【極品大吉】神級資安防禦護盾！",
                        "buff": "防禦加成 +100% ｜ 詐騙絕緣體質",
                        "desc": "今日您的資產結界穩如泰山！面對任何假冒老師帶單、高報酬空投誘惑都能一眼識破，守住每一分數位資產！"
                    },
                    {
                        "tier": "SR 史詩翡翠卡 ★★★★☆",
                        "icon": "🍀",
                        "grad": "linear-gradient(135deg, #065f46 0%, #10b981 55%, #0d9488 100%)",
                        "glow": "rgba(16, 185, 129, 0.5)",
                        "title": "【大吉】空投釣魚免疫達人！",
                        "buff": "釣魚識別力 +85% ｜ 零信任大師",
                        "desc": "遇到 Discord、Telegram 陌生私訊送免費代幣時，您冷靜核對官方網域並直接檢舉，成功躲過惡意授權陷阱！"
                    },
                    {
                        "tier": "SR 史詩翡翠卡 ★★★★☆",
                        "icon": "🎯",
                        "grad": "linear-gradient(135deg, #047857 0%, #34d399 55%, #059669 100%)",
                        "glow": "rgba(52, 211, 153, 0.5)",
                        "title": "【中吉】冷錢包守護神降臨！",
                        "buff": "私鑰安全值 +90% ｜ 離線金庫級",
                        "desc": "助記詞實體手抄並妥善保管、絕不截圖上傳雲端，這就是 Web3 世界裡最頂級的資產保命符！"
                    },
                    {
                        "tier": "R 稀有星耀卡 ★★★☆☆",
                        "icon": "💡",
                        "grad": "linear-gradient(135deg, #3730a3 0%, #6366f1 55%, #8b5cf6 100%)",
                        "glow": "rgba(99, 102, 241, 0.5)",
                        "title": "【小吉】合約授權檢視專家！",
                        "buff": "警覺心 +70% ｜ 精準授權控制",
                        "desc": "每次連接錢包簽署前，記得先確認授權額度是否合理，拒絕無腦按確認（盲簽）！"
                    },
                    {
                        "tier": "⚠️ 特別警戒卡 ★★★☆☆",
                        "icon": "🔥",
                        "grad": "linear-gradient(135deg, #9f1239 0%, #e11d48 55%, #db2777 100%)",
                        "glow": "rgba(225, 29, 72, 0.5)",
                        "title": "【防詐提醒】當心仿冒投資與釣魚連結！",
                        "buff": "防護預警啟動 ｜ 務必雙重查證",
                        "desc": "近期常出現偽造券商、交易所與假冒空投網站，點擊任何連結前請先丟進本平台的『防詐網址審核牆』驗明正身！"
                    }
                ]
                chosen = random.choice(fortunes)
                st.session_state.cookie_count += 1
                st.session_state.user_points += 30
                st.session_state.latest_cookie = chosen
                st.session_state.cookie_history.insert(0, chosen)
                st.rerun()
        else:
            st.warning("🔒 您今日的 3 次幸運餅乾盲盒額度已全部開啟完畢，明天再來試試手氣吧！")

        if st.session_state.latest_cookie:
            render_cookie_popup_effect(st.session_state.latest_cookie, st.session_state.cookie_count)

        if len(st.session_state.cookie_history) > 1:
            st.markdown("#### 🗂️ 本次工作階段已抽出的籤文紀錄：")
            for idx, item in enumerate(st.session_state.cookie_history[1:], 2):
                st.info(f"**{item['icon']} {item['title']}**（{item['tier']}）\n\n{item['desc']}")

    with col_g2:
        st.markdown("### 🏆 盲盒獎池與機制說明")
        st.info("""
        * **每日抽卡額度**：每位訪客每日限開 **3 次** 盲盒，每次必得 **+30 Coins** 學習積分。
        * **抽卡特效**：點擊後會以彈跳光環與流光卡片方式立即呈現抽中結果。
        * **卡片陣容**：涵蓋 SSR 金卡、SR 翡翠卡、R 星耀卡與防詐特別警戒卡。
        """)

# 5. 團隊分工
elif menu == "👥 團隊成員與 WBS 分工":
    st.header("👥 專題團隊成員與 WBS 工作分配")
    st.markdown("""
    * **指導老師**：杜建志 老師
    * **執行單位**：元培醫事科技大學 資訊管理系 (115學年度)
    * **團隊成員與職責分工**：
      1. **林俊磊** (學號：1121408006，電話：0908586559) — 專題總籌、需求分析與防詐指標設定
      2. **吳品毅** (學號：1121408004，電話：0905486080) — 系統介面與影音企劃
      3. **林建愷** (學號：1121408005，電話：0976230162) — 社群防詐動態牆與同儕驗證機制設計
      4. **楊杰斯** (學號：1121408026，電話：0975399476) — 官網與互動模擬系統實作
    """)
