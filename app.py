import streamlit as st
import streamlit.components.v1 as components
import random
import sqlite3
import os
import re
import html
import io
import base64
import json
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from datetime import datetime

try:
    from PIL import Image, ImageStat
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# 頁面配置
st.set_page_config(
    page_title="數位資產素養與社群防詐平台",
    page_icon="🛡️",
    layout="wide"
)

DB_PATH = "anti_scam.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ==========================================
# 🌐 多語系字典（支援 繁體中文 / English / 日本語）
# ==========================================
I18N = {
    "zh-TW": {
        "hero_title": "🛡️ 數位資產素養與社群防詐推廣平台",
        "hero_sub": "結合短影音微學習、台美股與加密貨幣多維度識詐引擎之新興互動生態系",
        "hero_tag": "🎓 115學年度元培醫事科技大學資管系畢業專題 ｜ 指導老師：杜建志 ｜ 組員：林俊磊、吳品毅、林建愷、楊杰斯",
        "pref_btn": "⚙️ 偏好設定",
        "pref_title": "個人化設定（右上角快速調整）",
        "lang_label": "🌐 介面語言（自動偵測 / 手動切換）",
        "font_label": "🔠 字體大小（自動適應 / 手動調整）",
        "auto_env_tip": "💡 已啟用「自動」模式：系統會依瀏覽器語系與螢幕寬度自動適應；您也可隨時手動覆蓋。",
        "visitor_label": "👤 當前登入訪客編號",
        "points_label": "⭐ 平台學習積分 (Coins)",
        "level_label": "🛡️ 資安素養防禦等級",
        "pts_unit": "點",
        "expander_rank": "📊 【點我展開】查看詳細資安防禦等級、同儕排名與積分賺取攻略",
        "sidebar_title": "🧭 探索平台功能",
        "menu_label": "請選擇互動專區：",
        "menu_items": [
            "🏠 專題核心與數位資產素養總覽",
            "🎬 短影音微學習專區",
            "🔍 防詐網址審核與留言牆",
            "🥠 幸運餅乾盲盒開箱",
            "👥 團隊成員與 WBS 分工"
        ],
        "vision_expander": "⚙️ 進階視覺辨識設定（選填）",
        "vision_key_label": "Gemini API Key（啟用 AI 看圖識詐）：",
        "vision_key_ph": "選填，未填仍可使用本機 OCR 與關鍵字分析",
        "cookie_header": "🥠 Lucky Cookie - 資安幸運餅乾盲盒開箱",
        "cookie_desc": "按下抽獎後全螢幕會進入心跳脈動等待氛圍，隨後在同一個全螢幕視窗直接滿版彈出抽中卡片；收下卡片後下方也會保留紀錄，可隨時再抽下一發！每位訪客每日享有 **3 次** 機會，每次可得 **+30 Coins**。",
        "cookie_台": "🎁 盲盒抽卡台（今日剩餘開箱次數：`{rem} / 3` 次）",
        "cookie_btn": "🥠⚡ 啟動心跳抽獎！（+30 Coins）",
        "cookie_empty_warn": "🔒 您今日的 3 次幸運餅乾盲盒額度已全部開啟完畢，明天再來試試手氣吧！",
        "cookie_result_header": "📜 開獎結果與抽籤紀錄區",
        "cookie_no_draw": "👇 尚未抽獎，點擊上方「啟動心跳抽獎」後，開獎結果會先全螢幕彈出再列在這裡！",
        "cookie_history_header": "🗂️ 歷史抽出紀錄（由新到舊）：",
        "cookie_pool_header": "🏆 盲盒獎池與機制說明",
        "cookie_pool_body": (
            "* **每日抽卡額度**：每位訪客每日限開 **3 次** 盲盒，每次必得 **+30 Coins** 學習積分。\n"
            "* **兩段式全螢幕開獎**：先全螢幕心跳脈動震動，接著在同一個全螢幕直接滿版彈出抽中卡片，點「收下卡片」回到頁面並保留下方紀錄。\n"
            "* **卡片陣容**：涵蓋 SSR 金卡、SR 翡翠卡、R 星耀卡與防詐特別警戒卡。"
        ),
    },
    "en": {
        "hero_title": "🛡️ Digital Asset Literacy & Anti-Scam Platform",
        "hero_sub": "Interactive Ecosystem Combining Micro-Learning Videos & Multi-Dimensional Scam Detection",
        "hero_tag": "🎓 Yuanpei University Dept. of Information Management Capstone ｜ Advisor: Chien-Chih Tu",
        "pref_btn": "⚙️ Preferences",
        "pref_title": "Personalization Settings",
        "lang_label": "🌐 Language (Auto / Manual)",
        "font_label": "🔠 Font Size (Auto / Manual)",
        "auto_env_tip": "💡 Auto mode adapts to your browser language & screen width; manual choices take effect immediately.",
        "visitor_label": "👤 Visitor ID",
        "points_label": "⭐ Learning Coins",
        "level_label": "🛡️ Defense Tier",
        "pts_unit": "pts",
        "expander_rank": "📊 [Expand] View Defense Tier, Peer Ranking & Coin Guide",
        "sidebar_title": "🧭 Platform Modules",
        "menu_label": "Select a section:",
        "menu_items": [
            "🏠 Overview & Asset Literacy",
            "🎬 Micro-Learning Videos",
            "🔍 URL & Screenshot Scanner",
            "🥠 Lucky Cookie Gacha",
            "👥 Team & WBS Roles"
        ],
        "vision_expander": "⚙️ Vision AI Settings (Optional)",
        "vision_key_label": "Gemini API Key (Image Scam Analysis):",
        "vision_key_ph": "Optional; falls back to local OCR & rules",
        "cookie_header": "🥠 Lucky Cookie - Cyber Defense Gacha",
        "cookie_desc": "Starts with a full-screen heartbeat anticipation phase, then reveals your drawn card full-screen in the same overlay before settling into history below! Up to **3 draws/day**, **+30 Coins** each.",
        "cookie_台": "🎁 Gacha Machine (Draws left today: `{rem} / 3`)",
        "cookie_btn": "🥠⚡ Start Heartbeat Draw! (+30 Coins)",
        "cookie_empty_warn": "🔒 You've used all 3 Lucky Cookie draws for today. Come back tomorrow!",
        "cookie_result_header": "📜 Draw Results & History",
        "cookie_no_draw": "👇 No draws yet. Click 'Start Heartbeat Draw' above to see the full-screen reveal!",
        "cookie_history_header": "🗂️ Previous Draws (Newest First):",
        "cookie_pool_header": "🏆 Gacha Pool & Rules",
        "cookie_pool_body": (
            "* **Daily Limit**: Up to **3 draws** per visitor per day, **+30 Coins** per draw.\n"
            "* **Two-Stage Full-Screen Reveal**: Heartbeat wait first, then full-screen card pop-up in the same overlay.\n"
            "* **Card Tiers**: SSR Gold, SR Emerald, R Starlight & Scam Alert cards."
        ),
    },
    "ja": {
        "hero_title": "🛡️ デジタル資産リテラシー＆詐欺対策プラットフォーム",
        "hero_sub": "ショート動画マイクロ学習×株式・暗号資産マルチ次元詐欺検知エコシステム",
        "hero_tag": "🎓 元培医事科技大学 情報管理学科 卒業制作 ｜ 指導教員：杜建志",
        "pref_btn": "⚙️ 個人設定",
        "pref_title": "パーソナライズ設定",
        "lang_label": "🌐 言語（自動検出 / 手動切替）",
        "font_label": "🔠 文字サイズ（自動調整 / 手動切替）",
        "auto_env_tip": "💡 自動モードはブラウザ言語と画面幅に連動します。手動選択もすぐに反映されます。",
        "visitor_label": "👤 ゲストID",
        "points_label": "⭐ 学習コイン (Coins)",
        "level_label": "🛡️ 防御ランク",
        "pts_unit": "pt",
        "expander_rank": "📊【展開】防御ランク・ランキング・コイン獲得方法を見る",
        "sidebar_title": "🧭 機能メニュー",
        "menu_label": "エリアを選択：",
        "menu_items": [
            "🏠 概要と資産リテラシー",
            "🎬 ショート動画マイクロ学習",
            "🔍 URL・スクショ詐欺判定",
            "🥠 フォーチュンクッキーガチャ",
            "👥 チーム構成とWBS分担"
        ],
        "vision_expander": "⚙️ 画像解析AI設定（任意）",
        "vision_key_label": "Gemini API Key（画像から詐欺判定）：",
        "vision_key_ph": "任意（未入力でもローカル解析が動作）",
        "cookie_header": "🥠 Lucky Cookie - セキュリティ開運ガチャ",
        "cookie_desc": "全画面の鼓動演出のあと、同じ全画面オーバーレイのまま当選カードがポップアップ表示され、閉じると下部の履歴にも残ります（1日 **3回** まで、毎回 **+30 Coins**）。",
        "cookie_台": "🎁 ガチャ台（本日の残り回数：`{rem} / 3` 回）",
        "cookie_btn": "🥠⚡ ハートビート抽選スタート！（+30 Coins）",
        "cookie_empty_warn": "🔒 本日の幸運クッキー（3回）はすべて開封済みです。また明日お試しください！",
        "cookie_result_header": "📜 抽選結果と履歴エリア",
        "cookie_no_draw": "👇 まだ引いていません。上のボタンを押すと全画面演出のあとに表示されます！",
        "cookie_history_header": "🗂️ 過去の抽選履歴（新しい順）：",
        "cookie_pool_header": "🏆 ガチャラインナップとルール",
        "cookie_pool_body": (
            "* **1日の上限**：1日 **3回** まで開封可能、毎回 **+30 Coins** 獲得。\n"
            "* **2段階フルスクリーン演出**：鼓動待機から同じ全画面のまま当選カードへ切替。\n"
            "* **カード種類**：SSRゴールド、SRエメラルド、Rスターライト、警戒カード。"
        ),
    }
}


def init_session_defaults():
    defaults = {
        "user_id": f"Student-{random.randint(10000, 99999)}",
        "user_points": 0,
        "cookie_count": 0,
        "cookie_history": [],
        "latest_cookie": None,
        "play_draw_anim": False,
        "completed_units": [],
        "current_unit_idx": 0,
        "just_passed_unit": None,
        "last_url_analysis": None,
        "lang_mode": "自動 (Auto)",
        "font_mode": "自動 (Auto)",
        "detected_lang": "zh-TW",
        "detected_font_px": 17.5,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_session_defaults()


def sync_browser_environment():
    qp = st.query_params
    if "auto_lang" in qp:
        raw_lang = str(qp["auto_lang"]).lower()
        if raw_lang.startswith("en"):
            st.session_state.detected_lang = "en"
        elif raw_lang.startswith("ja"):
            st.session_state.detected_lang = "ja"
        else:
            st.session_state.detected_lang = "zh-TW"

    if "auto_w" in qp:
        try:
            w = int(qp["auto_w"])
            if w <= 640:
                st.session_state.detected_font_px = 16.0
            elif w >= 1600:
                st.session_state.detected_font_px = 19.0
            else:
                st.session_state.detected_font_px = 17.5
        except ValueError:
            pass

    probe_html = """
    <script>
        (function() {
            const url = new URL(window.parent.location.href);
            const navLang = (navigator.language || "zh-TW").slice(0, 5);
            const winW = String(window.parent.innerWidth || window.innerWidth || 1280);
            let changed = false;
            if (url.searchParams.get("auto_lang") !== navLang) {
                url.searchParams.set("auto_lang", navLang);
                changed = true;
            }
            if (url.searchParams.get("auto_w") !== winW) {
                url.searchParams.set("auto_w", winW);
                changed = true;
            }
            if (changed) {
                window.history.replaceState({}, "", url.toString());
            }
        })();
    </script>
    """
    components.html(probe_html, height=0, width=0)


sync_browser_environment()


def resolve_active_lang() -> str:
    mode = st.session_state.lang_mode
    if mode == "繁體中文":
        return "zh-TW"
    if mode == "English":
        return "en"
    if mode == "日本語":
        return "ja"
    return st.session_state.detected_lang


def resolve_base_font_px() -> float:
    mode = st.session_state.font_mode
    if mode == "標準 (17px)":
        return 17.0
    if mode == "大字 (20px)":
        return 20.0
    if mode == "特大字 (23px)":
        return 23.0
    return float(st.session_state.detected_font_px)


active_lang = resolve_active_lang()
base_px = resolve_base_font_px()
t = I18N.get(active_lang, I18N["zh-TW"])

# ==========================================
# 🎨 全局生動活潑 CSS 視覺設計（動態字級變數 + 圓角漸層 + 懸浮動效）
# ==========================================
st.markdown("""
<style>
    :root {
        --base-font-size: __BASE_PX__px;
    }

    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
        font-size: var(--base-font-size) !important;
    }

    p, li, label, .stMarkdown, .stText, div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li {
        font-size: var(--base-font-size) !important;
        line-height: 1.72 !important;
        overflow-wrap: break-word !important;
    }

    h1 {
        font-size: calc(var(--base-font-size) * 1.35) !important;
    }
    h2, .stHeading h2 {
        font-size: calc(var(--base-font-size) * 1.12) !important;
    }
    h3, .stHeading h3 {
        font-size: calc(var(--base-font-size) * 0.92) !important;
    }

    section[data-testid="stSidebar"] * {
        font-size: calc(var(--base-font-size) * 0.95) !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        font-size: calc(var(--base-font-size) * 0.9) !important;
    }

    input, textarea, div[data-baseweb="select"] > div {
        border-radius: 14px !important;
        font-size: var(--base-font-size) !important;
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
        font-size: calc(var(--base-font-size) * 0.95) !important;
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
        padding: 26px 32px;
        border-radius: 24px;
        box-shadow: 0 14px 36px rgba(109, 40, 217, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.18);
        margin-bottom: 20px;
    }
    .hero-title {
        font-size: calc(var(--base-font-size) * 1.32);
        font-weight: 800;
        color: #ffffff;
        margin: 0 0 8px 0;
        text-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }
    .hero-sub {
        font-size: calc(var(--base-font-size) * 0.72);
        color: #e0e7ff;
        margin: 0 0 14px 0;
    }
    .hero-tag {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        backdrop-filter: blur(6px);
        padding: 7px 15px;
        border-radius: 999px;
        font-size: calc(var(--base-font-size) * 0.62);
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
        font-size: calc(var(--base-font-size) * 0.65);
        color: #cbd5e1;
        margin-bottom: 8px;
    }
    .stat-value {
        font-size: calc(var(--base-font-size) * 0.95);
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
""".replace("__BASE_PX__", str(base_px)), unsafe_allow_html=True)


def render_quiz_win_effect(stage_num: int, unit_title: str, praise_msg: str):
    s_num = html.escape(str(stage_num))
    u_title = html.escape(unit_title)
    praise = html.escape(praise_msg)

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
        body { margin: 0; padding: 8px 4px; background: transparent; color: #fff; overflow: hidden; }

        @keyframes winBounce {
            0% { opacity: 0; transform: scale(0.6) translateY(16px); }
            55% { opacity: 1; transform: scale(1.04) translateY(-3px); }
            80% { transform: scale(0.99) translateY(0px); }
            100% { opacity: 1; transform: scale(1) translateY(0px); }
        }

        @keyframes haloExpand {
            0% { transform: scale(0.94); opacity: 0.9; }
            100% { transform: scale(1.22); opacity: 0; }
        }

        @keyframes trophyBob {
            0%, 100% { transform: translateY(0px) rotate(-4deg); }
            50% { transform: translateY(-6px) rotate(5deg); }
        }

        .win-wrap {
            position: relative;
            animation: winBounce 0.6s cubic-bezier(0.22, 1.3, 0.36, 1) forwards;
        }

        .win-halo {
            position: absolute;
            inset: -5px;
            border-radius: 24px;
            border: 3px solid rgba(52, 211, 153, 0.85);
            animation: haloExpand 0.95s ease-out forwards;
            pointer-events: none;
        }

        .win-card {
            background: linear-gradient(135deg, #065f46 0%, #059669 55%, #0d9488 100%);
            border: 2px solid rgba(167, 243, 208, 0.7);
            border-radius: 22px;
            padding: 18px 22px;
            box-shadow: 0 12px 30px rgba(16, 185, 129, 0.38);
        }

        .win-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 8px;
        }

        .win-pill {
            background: rgba(0, 0, 0, 0.25);
            padding: 4px 13px;
            border-radius: 999px;
            font-size: 14px;
            font-weight: 700;
            color: #ecfdf5;
        }

        .coin-pill {
            background: linear-gradient(90deg, #f59e0b, #fbbf24);
            color: #1e293b;
            padding: 4px 14px;
            border-radius: 999px;
            font-size: 14.5px;
            font-weight: 800;
            box-shadow: 0 4px 12px rgba(251, 191, 36, 0.45);
        }

        .win-body {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .trophy {
            font-size: 40px;
            line-height: 1;
            animation: trophyBob 1.5s ease-in-out infinite;
        }

        .win-title {
            font-size: 20px;
            font-weight: 800;
            margin-bottom: 4px;
        }

        .win-sub {
            font-size: 15.5px;
            color: #ecfdf5;
            line-height: 1.5;
        }
    </style>
    </head>
    <body>
        <div class="win-wrap">
            <div class="win-halo"></div>
            <div class="win-card">
                <div class="win-top">
                    <span class="win-pill">🛡️ 第 __S_NUM__ 關防禦達成・__U_TITLE__</span>
                    <span class="coin-pill">⭐ 榮譽入帳 +50 Coins</span>
                </div>
                <div class="win-body">
                    <div class="trophy">🏆</div>
                    <div>
                        <div class="win-title">太帥了！你成功守住數位資產防線！</div>
                        <div class="win-sub">__PRAISE__</div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """.replace("__S_NUM__", s_num).replace("__U_TITLE__", u_title).replace("__PRAISE__", praise)
    components.html(html_code, height=165)


def trigger_full_screen_heartbeat_draw(draw_seq: int, card: dict):
    overlay_id = f"lucky-heartbeat-overlay-{draw_seq}"
    style_id = f"lucky-heartbeat-style-{draw_seq}"

    tier = html.escape(card["tier"])
    buff = html.escape(card["buff"])
    title = html.escape(card["title"])
    desc = html.escape(card["desc"])
    icon = html.escape(card["icon"])
    grad = card["grad"]
    glow = card["glow"]

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        html, body { margin: 0; padding: 0; width: 0; height: 0; overflow: visible; background: transparent; }
    </style>
    </head>
    <body>
        <script>
            (function() {
                const doc = window.parent.document;
                const overlayId = "__OVERLAY_ID__";
                const styleId = "__STYLE_ID__";
                const oldOverlay = doc.getElementById(overlayId);
                const oldStyle = doc.getElementById(styleId);
                if (oldOverlay) oldOverlay.remove();
                if (oldStyle) oldStyle.remove();

                const style = doc.createElement("style");
                style.id = styleId;
                style.textContent = `
                    @keyframes hbPulse {
                        0%, 100% {
                            box-shadow: inset 0 0 85px rgba(244, 63, 94, 0.35), inset 0 0 160px rgba(245, 158, 11, 0.18);
                        }
                        50% {
                            box-shadow: inset 0 0 135px rgba(244, 63, 94, 0.72), inset 0 0 240px rgba(251, 191, 36, 0.34);
                        }
                    }
                    @keyframes hbShake {
                        0%, 100% { transform: translateX(0) rotate(0deg) scale(1); }
                        20% { transform: translateX(-14px) rotate(-18deg) scale(1.1); }
                        40% { transform: translateX(14px) rotate(18deg) scale(1.16); }
                        60% { transform: translateX(-12px) rotate(-15deg) scale(1.22); }
                        80% { transform: translateX(12px) rotate(15deg) scale(1.28); }
                    }
                    @keyframes hbPing {
                        0% { transform: scale(0.55); opacity: 0.95; }
                        100% { transform: scale(2.8); opacity: 0; }
                    }
                    @keyframes hbTextBlink {
                        0%, 100% { opacity: 1; transform: scale(1); }
                        50% { opacity: 0.72; transform: scale(1.04); }
                    }
                    @keyframes revealPop {
                        0% { opacity: 0; transform: scale(0.55) translateY(30px); }
                        60% { opacity: 1; transform: scale(1.04) translateY(-6px); }
                        100% { opacity: 1; transform: scale(1) translateY(0); }
                    }
                    @keyframes shineSweepFull {
                        0% { left: -120%; }
                        60%, 100% { left: 165%; }
                    }
                    @keyframes floatIconBig {
                        0%, 100% { transform: translateY(0px) scale(1); }
                        50% { transform: translateY(-8px) scale(1.08); }
                    }
                    #__OVERLAY_ID__ {
                        position: fixed;
                        inset: 0;
                        z-index: 999999;
                        background: radial-gradient(circle at center, rgba(30, 27, 75, 0.90) 0%, rgba(9, 13, 28, 0.97) 100%);
                        backdrop-filter: blur(8px);
                        display: flex;
                        flex-direction: column;
                        align-items: center;
                        justify-content: center;
                        padding: 24px;
                        animation: hbPulse 0.48s ease-in-out 4;
                        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    }
                    #__OVERLAY_ID__ .phase-wait {
                        display: flex;
                        flex-direction: column;
                        align-items: center;
                        justify-content: center;
                        gap: 18px;
                        position: relative;
                    }
                    #__OVERLAY_ID__ .hb-ring {
                        position: absolute;
                        width: 160px;
                        height: 160px;
                        border-radius: 50%;
                        border: 3px solid rgba(251, 191, 36, 0.75);
                        animation: hbPing 0.65s ease-out infinite;
                    }
                    #__OVERLAY_ID__ .hb-cookie {
                        position: relative;
                        font-size: 108px;
                        filter: drop-shadow(0 0 28px rgba(244, 63, 94, 0.75)) drop-shadow(0 0 42px rgba(251, 191, 36, 0.6));
                        animation: hbShake 0.24s ease-in-out infinite;
                        z-index: 2;
                    }
                    #__OVERLAY_ID__ .hb-label {
                        position: relative;
                        z-index: 2;
                        font-size: 26px;
                        font-weight: 900;
                        color: #fef08a;
                        letter-spacing: 2px;
                        text-shadow: 0 0 18px rgba(244, 63, 94, 0.9);
                        animation: hbTextBlink 0.36s ease-in-out infinite;
                        text-align: center;
                    }
                    #__OVERLAY_ID__ .hb-sub {
                        position: relative;
                        z-index: 2;
                        font-size: 17px;
                        font-weight: 700;
                        color: #fda4af;
                        letter-spacing: 1px;
                    }
                    #__OVERLAY_ID__ .phase-result {
                        display: none;
                        width: min(680px, 94vw);
                        position: relative;
                        overflow: hidden;
                        background: __GRAD__;
                        border-radius: 28px;
                        padding: 32px 34px;
                        border: 3px solid rgba(255, 255, 255, 0.65);
                        box-shadow: 0 20px 60px __GLOW__, 0 0 80px rgba(255, 255, 255, 0.2);
                        color: #ffffff;
                        animation: revealPop 0.55s cubic-bezier(0.22, 1.28, 0.36, 1) forwards;
                    }
                    #__OVERLAY_ID__ .shine-full {
                        position: absolute;
                        top: 0;
                        left: -120%;
                        width: 55%;
                        height: 100%;
                        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.42), transparent);
                        transform: skewX(-22deg);
                        animation: shineSweepFull 2.2s ease-in-out infinite;
                        pointer-events: none;
                    }
                    #__OVERLAY_ID__ .res-top {
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                        flex-wrap: wrap;
                        gap: 10px;
                        margin-bottom: 18px;
                    }
                    #__OVERLAY_ID__ .res-tier {
                        background: rgba(0, 0, 0, 0.34);
                        padding: 6px 16px;
                        border-radius: 999px;
                        font-size: 15.5px;
                        font-weight: 800;
                    }
                    #__OVERLAY_ID__ .res-seq {
                        background: rgba(255, 255, 255, 0.26);
                        padding: 6px 16px;
                        border-radius: 999px;
                        font-size: 15px;
                        font-weight: 800;
                    }
                    #__OVERLAY_ID__ .res-center {
                        display: flex;
                        flex-direction: column;
                        align-items: center;
                        text-align: center;
                        gap: 12px;
                        margin: 12px 0 20px 0;
                    }
                    #__OVERLAY_ID__ .res-icon {
                        font-size: 76px;
                        line-height: 1;
                        filter: drop-shadow(0 6px 18px rgba(0,0,0,0.35));
                        animation: floatIconBig 1.8s ease-in-out infinite;
                    }
                    #__OVERLAY_ID__ .res-title {
                        font-size: 28px;
                        font-weight: 900;
                        text-shadow: 0 3px 12px rgba(0,0,0,0.3);
                    }
                    #__OVERLAY_ID__ .res-buff {
                        font-size: 16.5px;
                        font-weight: 700;
                        background: rgba(0, 0, 0, 0.22);
                        padding: 5px 16px;
                        border-radius: 999px;
                    }
                    #__OVERLAY_ID__ .res-desc {
                        background: rgba(255, 255, 255, 0.18);
                        padding: 16px 20px;
                        border-radius: 16px;
                        font-size: 17px;
                        line-height: 1.65;
                        margin-bottom: 22px;
                    }
                    #__OVERLAY_ID__ .res-close-btn {
                        display: block;
                        width: 100%;
                        padding: 14px 20px;
                        border-radius: 999px;
                        border: 2px solid rgba(255,255,255,0.75);
                        background: rgba(15, 23, 42, 0.85);
                        color: #ffffff;
                        font-size: 18px;
                        font-weight: 800;
                        cursor: pointer;
                        transition: transform 0.2s ease, background 0.2s ease;
                    }
                    #__OVERLAY_ID__ .res-close-btn:hover {
                        transform: scale(1.02);
                        background: rgba(15, 23, 42, 1);
                    }
                `;
                doc.head.appendChild(style);

                const overlay = doc.createElement("div");
                overlay.id = overlayId;
                overlay.innerHTML = `
                    <div class="phase-wait" id="wait-__OVERLAY_ID__">
                        <div class="hb-ring"></div>
                        <div class="hb-cookie">🥠</div>
                        <div class="hb-label">⚡ 幸運餅乾抽獎進行中...</div>
                        <div class="hb-sub">心跳加速！好運即將揭曉</div>
                    </div>
                    <div class="phase-result" id="res-__OVERLAY_ID__">
                        <div class="shine-full"></div>
                        <div class="res-top">
                            <span class="res-tier">__TIER__</span>
                            <span class="res-seq">🎉 第 __DRAW_SEQ__ 抽 ｜ +30 Coins</span>
                        </div>
                        <div class="res-center">
                            <div class="res-icon">__ICON__</div>
                            <div class="res-title">__TITLE__</div>
                            <div class="res-buff">__BUFF__</div>
                        </div>
                        <div class="res-desc">📜 <b>防詐錦囊：</b>__DESC__</div>
                        <button class="res-close-btn" id="close-__OVERLAY_ID__">✨ 收下卡片，回到頁面</button>
                    </div>
                `;
                doc.body.appendChild(overlay);

                setTimeout(() => {
                    const waitEl = doc.getElementById("wait-__OVERLAY_ID__");
                    const resEl = doc.getElementById("res-__OVERLAY_ID__");
                    if (waitEl) waitEl.style.display = "none";
                    if (resEl) resEl.style.display = "block";
                    overlay.style.animation = "none";
                }, 1600);

                const closeOverlay = () => {
                    const el = doc.getElementById(overlayId);
                    const st = doc.getElementById(styleId);
                    if (el) el.remove();
                    if (st) st.remove();
                };
                overlay.querySelector("#close-__OVERLAY_ID__").addEventListener("click", closeOverlay);
                overlay.addEventListener("click", (e) => {
                    if (e.target === overlay && doc.getElementById("res-__OVERLAY_ID__").style.display === "block") {
                        closeOverlay();
                    }
                });
            })();
        </script>
    </body>
    </html>
    """.replace("__OVERLAY_ID__", overlay_id).replace("__STYLE_ID__", style_id).replace("__GRAD__", grad).replace("__GLOW__", glow).replace("__TIER__", tier).replace("__BUFF__", buff).replace("__DRAW_SEQ__", str(draw_seq)).replace("__ICON__", icon).replace("__TITLE__", title).replace("__DESC__", desc)

    components.html(html_code, height=0, width=0)


def render_cookie_result_card(card: dict, draw_seq: int, label_prefix: str = "🎉 最新抽中結果"):
    tier = html.escape(card["tier"])
    buff = html.escape(card["buff"])
    title = html.escape(card["title"])
    desc = html.escape(card["desc"])
    icon = html.escape(card["icon"])
    prefix = html.escape(label_prefix)
    grad = card["grad"]
    glow = card["glow"]

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
        body { margin: 0; padding: 6px 4px; background: transparent; color: #fff; overflow: hidden; }

        @keyframes settleIn {
            0% { opacity: 0; transform: translateY(22px) scale(0.96); }
            100% { opacity: 1; transform: translateY(0) scale(1); }
        }

        @keyframes shineSweep {
            0% { left: -120%; }
            55%, 100% { left: 165%; }
        }

        @keyframes floatIcon {
            0%, 100% { transform: translateY(0px) scale(1); }
            50% { transform: translateY(-5px) scale(1.08); }
        }

        .card {
            position: relative;
            overflow: hidden;
            background: __GRAD__;
            border-radius: 22px;
            padding: 20px 24px;
            border: 2px solid rgba(255,255,255,0.45);
            box-shadow: 0 12px 30px __GLOW__;
            animation: settleIn 0.45s ease-out forwards;
        }
        .shine {
            position: absolute;
            top: 0;
            left: -120%;
            width: 55%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.38), transparent);
            transform: skewX(-22deg);
            animation: shineSweep 2.5s ease-in-out infinite;
            pointer-events: none;
        }
        .top-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            flex-wrap: wrap;
            margin-bottom: 10px;
        }
        .badge {
            background: rgba(0, 0, 0, 0.32);
            padding: 5px 14px;
            border-radius: 999px;
            font-size: 14.5px;
            font-weight: 700;
        }
        .crack-tag {
            background: rgba(255, 255, 255, 0.24);
            padding: 4px 13px;
            border-radius: 999px;
            font-size: 13.5px;
            font-weight: 700;
        }
        .main-line {
            display: flex;
            align-items: center;
            gap: 14px;
            margin: 8px 0 12px 0;
        }
        .big-icon {
            font-size: 44px;
            line-height: 1;
            animation: floatIcon 1.8s ease-in-out infinite;
        }
        .title {
            font-size: 21px;
            font-weight: 800;
            text-shadow: 0 2px 8px rgba(0,0,0,0.25);
        }
        .desc {
            background: rgba(255, 255, 255, 0.16);
            padding: 12px 16px;
            border-radius: 14px;
            font-size: 15.5px;
            line-height: 1.6;
        }
    </style>
    </head>
    <body>
        <div class="card">
            <div class="shine"></div>
            <div class="top-row">
                <span class="badge">__TIER__ ｜ __BUFF__</span>
                <span class="crack-tag">__PREFIX__ #__DRAW_SEQ__</span>
            </div>
            <div class="main-line">
                <div class="big-icon">__ICON__</div>
                <div class="title">__TITLE__</div>
            </div>
            <div class="desc">📜 <b>防詐錦囊：</b>__DESC__</div>
        </div>
    </body>
    </html>
    """.replace("__GRAD__", grad).replace("__GLOW__", glow).replace("__TIER__", tier).replace("__BUFF__", buff).replace("__PREFIX__", prefix).replace("__DRAW_SEQ__", str(draw_seq)).replace("__ICON__", icon).replace("__TITLE__", title).replace("__DESC__", desc)
    components.html(html_code, height=225)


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


def is_valid_url_input(raw_url: str) -> tuple[bool, str]:
    s = raw_url.strip()
    if not s or " " in s:
        return False, "網址不可為空白或包含空格。"
    if s.startswith(".") or s.endswith("."):
        return False, "網址不可直接以「.」開頭或結尾（若只有截圖而沒有完整網址，可留空網址欄並直接上傳截圖分析）。"

    full_url = normalize_url(s)
    parsed = urlparse(full_url)
    if parsed.scheme not in ("http", "https"):
        return False, "僅支援 http:// 或 https:// 開頭的網頁連結。"

    hostname = (parsed.hostname or "").lower()
    if not hostname or "." not in hostname:
        return False, "請輸入包含完整網域的網址（例如 `https://www.twse.com.tw`），或留空改用截圖分析。"

    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", hostname):
        octets = hostname.split(".")
        if all(0 <= int(o) <= 255 for o in octets):
            return True, ""
        return False, "IP 位址數值不合法。"

    labels = hostname.split(".")
    if any(not lbl for lbl in labels):
        return False, "網域格式不正確（不可包含連續的點）。"

    for lbl in labels:
        if not re.match(r"^[a-z0-9-]+$", lbl) or lbl.startswith("-") or lbl.endswith("-"):
            return False, "網域名稱包含不合法字元。"

    tld = labels[-1]
    if not (re.match(r"^[a-z]{2,24}$", tld) or tld.startswith("xn--")):
        return False, f"頂級網域（`.{tld}`）格式不正確，請確認是否拼寫錯誤。"

    return True, ""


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


def analyze_uploaded_image(image_bytes: bytes, file_name: str, api_key: str = "") -> dict:
    width, height = 0, 0
    quality_notes = []
    if HAS_PIL:
        try:
            img = Image.open(io.BytesIO(image_bytes))
            width, height = img.size
            if width < 260 or height < 180:
                quality_notes.append(f"圖片解析度偏低（{width}×{height} px），細節與網址文字可能難以辨認。")
            gray = img.convert("L")
            stat = ImageStat.Stat(gray)
            if stat.stddev[0] < 12:
                quality_notes.append("圖片畫面對比度極低（可能為全黑、全白或過度模糊截圖）。")
        except Exception:
            quality_notes.append("無法讀取圖片完整尺寸資訊。")

    extracted_text = ""
    vision_summary = ""
    extracted_urls = []
    engine_used = "本機影像結構與關鍵字掃描"

    clean_key = (api_key or "").strip()
    if clean_key:
        try:
            b64_data = base64.b64encode(image_bytes).decode("utf-8")
            mime_type = "image/png" if file_name.lower().endswith(".png") else "image/jpeg"
            prompt = (
                "你是一位台灣數位資產與網路防詐分析師。請檢視這張截圖並用繁體中文簡潔回答："
                "1. 截圖顯示什麼平台、網站或對話情境（用途介紹）？"
                "2. 畫面中是否有網址、交易所名稱、投資帶單、授權請求或官方通報資訊？"
                "3. 若畫面過於模糊、裁切不全或缺少關鍵網址/對話上下文，請明確列出需要使用者補充哪些資訊。"
            )
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": mime_type, "data": b64_data}}
                    ]
                }]
            }
            req = Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={clean_key}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                vision_summary = "".join(p.get("text", "") for p in parts).strip()
                if vision_summary:
                    extracted_text = vision_summary
                    engine_used = "Gemini 視覺多模態識詐引擎"
        except Exception as e:
            quality_notes.append(f"雲端視覺模型連線失敗，已自動切換為本機圖片分析（{str(e)[:40]}）。")

    if not extracted_text and HAS_PIL:
        try:
            import pytesseract
            img = Image.open(io.BytesIO(image_bytes))
            extracted_text = pytesseract.image_to_string(img, lang="chi_tra+eng").strip()
            if extracted_text:
                engine_used = "本機 OCR 圖文辨識引擎"
        except Exception:
            pass

    if not extracted_text:
        try:
            import easyocr
            reader = easyocr.Reader(["ch_tra", "en"], gpu=False, verbose=False)
            results = reader.readtext(image_bytes, detail=0)
            extracted_text = " ".join(results).strip()
            if extracted_text:
                engine_used = "本機 EasyOCR 圖文辨識引擎"
        except Exception:
            pass

    if extracted_text:
        extracted_urls = re.findall(r"https?://[^\s\)\]\>\"']+", extracted_text)

    missing_reasons = list(quality_notes)
    if len(extracted_text.strip()) < 12 and not vision_summary:
        missing_reasons.append(
            "無法從截圖中自動萃取出足夠的文字或完整網址（可能是純照片、截圖裁切過小，或本機尚未啟用 OCR／視覺模型）。"
        )

    needs_more_info = len(missing_reasons) > 0 and len(extracted_text.strip()) < 15

    return {
        "width": width,
        "height": height,
        "engine_used": engine_used,
        "extracted_text": extracted_text,
        "vision_summary": vision_summary,
        "extracted_urls": extracted_urls,
        "needs_more_info": needs_more_info,
        "missing_reasons": missing_reasons
    }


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
    hit_brands: list[str],
    has_image_only: bool = False,
    combined_text: str = ""
) -> str:
    url_lower = full_url.lower()
    txt_lower = combined_text.lower()

    if has_image_only:
        if any(k in txt_lower for k in ["交易所", "合約交易", "現貨", "usdt", "btc", "eth"]):
            return "根據上傳截圖與說明內容，這是一則與**加密貨幣交易所／數位資產交易**相關的頁面或通報畫面，常見手法為標榜『低手續費、快速註冊、全天候客服』誘導入金。"
        if any(k in txt_lower for k in ["飆股", "帶單", "內線", "老師", "群組", "保證獲利"]):
            return "根據上傳截圖與說明內容，這是一則**投資群組／老師帶單**相關畫面，通常透過社群軟體拉人入群並誘導匯款或操作假平台。"
        if any(k in txt_lower for k in ["空投", "airdrop", "permit", "助記詞", "私鑰", "錢包"]):
            return "根據上傳截圖與說明內容，這是一則**Web3 錢包／空投授權**相關畫面，須嚴防惡意合約授權或竊取助記詞之釣魚陷阱。"
        return "這是一份**純截圖通報紀錄**，系統已結合您提供的截圖與文字說明進行風險檢視。"

    if "findbiz.nat.gov.tw" in hostname:
        return "這是經濟部商業發展署『商工登記公示資料查詢服務』官方頁面，用途是查詢台灣公司行號、統編與商業登記狀態，常用於核實投資公司或機構是否合法立案。"
    if is_gov:
        return f"這是政府官方機關或公共服務網站（`{reg_domain}`），通常用於政策公告、行政申辦或官方資料查證。"
    if is_edu:
        return f"這是大專院校或學術教育機構網站（`{reg_domain}`），用於教學研究、校園行政或教育資源發布。"
    if is_shortener:
        return f"這是第三方短網址跳轉服務（`{reg_domain}`），用途是把原本較長的網址縮短方便傳送，但無法從網址外觀直接看出最終目的地。"
    if hit_brands:
        return (
            f"這是包含知名平台字樣（{', '.join(hit_brands)}）但非官方主網域的外部頁面（`{reg_domain}`），"
            f"常見於活動導流頁，但也高度可能是偽裝成官方客服、空投領獎或投資登入頁的釣魚網站。"
        )
    if in_tw_stock:
        return f"這是台灣證券、銀行或金融投資相關官方／合規網站（`{reg_domain}`），主要提供台股行情、公開資訊查詢或證券交易服務。"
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


def analyze_url_comprehensive(raw_url: str, comment: str = "", image_info: dict | None = None) -> dict:
    has_url = bool(raw_url.strip())
    full_url = normalize_url(raw_url) if has_url else ""
    parsed = urlparse(full_url) if has_url else None
    hostname = (parsed.hostname or "").lower() if parsed else ""
    path_and_query = f"{parsed.path}?{parsed.query}".lower() if parsed else ""
    reg_domain = extract_registered_domain(hostname) if hostname else "純圖片／無網址通報"

    img_text = (image_info or {}).get("extracted_text", "")
    combined_text = f"{comment}\n{img_text}".strip()
    comment_lower = combined_text.lower()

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
    if not has_url:
        domain_category = "🖼️ 截圖證據 / 情境通報"
    elif is_gov:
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

    score = 15 if not has_url else 10
    reasons = []
    hit_brands = []

    if has_url:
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

        high_risk_tlds = (".xyz", ".top", ".click", ".vip", ".loan", ".gq", ".tk", ".ml", ".ga", ".cf", ".shop", ".live", ".icu", ".cyou", ".ljs")
        if is_shortener:
            score += 25
            reasons.append(f"使用短網址服務（{reg_domain}），實際最終跳轉網址被隱藏，點擊前宜謹慎。")
        elif any(hostname.endswith(tld) for tld in high_risk_tlds):
            score += 30
            reasons.append("使用較常見於免洗、促銷或高風險活動的非常見網域後綴。")

        brand_impersonation_terms = [
            "uniswap", "metamask", "binance", "okx", "bybit", "coinbase", "trustwallet",
            "yuanta", "fubon", "cathay", "esun", "ctbc", "kgi", "sinopac", "twse",
            "schwab", "fidelity", "robinhood", "interactivebrokers", "nasdaq", "shopee", "momo"
        ]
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
        ("代操", 25), ("入金", 18), ("出金困難", 30), ("凍結", 25),
        ("快速註冊", 18), ("立即開戶", 18), ("合約交易", 15), ("全天候客服", 12),
        ("金管會確認", 35), ("高風險訊息", 35), ("網路詐騙通報", 30)
    ]
    hit_comment_kw = []
    for phrase, pts_add in scam_comment_patterns:
        if phrase in comment_lower or phrase in path_and_query:
            score += pts_add
            hit_comment_kw.append(phrase)
    if hit_comment_kw:
        reasons.append(f"截圖文字或留言出現高風險投資／交易所／官方通報線索（{', '.join(hit_comment_kw)}）。")

    score = max(0, min(100, score))

    needs_clarification = False
    clarification_prompts = []
    if image_info and image_info.get("needs_more_info") and not has_url and len(comment.strip()) < 15:
        needs_clarification = True
        clarification_prompts.extend(image_info.get("missing_reasons", []))
        clarification_prompts.append("建議補充：(1) 對方傳送的完整或部分網址／LINE ID；(2) 對話或宣傳文案內容；(3) 對方是否要求轉帳、入金或簽署錢包授權。")
    elif not has_url and not image_info and len(comment.strip()) < 15:
        needs_clarification = True
        clarification_prompts.append("目前提供的描述過短，請補充網址、截圖或更完整的對話／平台說明，以便精準判斷風險。")

    if needs_clarification:
        badge = "🟡 資訊不足 / 難以單憑目前畫面判定（請補充線索）"
        level_label = "需補充資訊"
    elif score >= 65:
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
        hit_brands=hit_brands,
        has_image_only=(not has_url),
        combined_text=combined_text
    )

    return {
        "normalized_url": full_url if has_url else "（純截圖通報・未提供完整網址）",
        "reg_domain": reg_domain,
        "category": domain_category,
        "purpose_intro": purpose_intro,
        "score": score,
        "badge": badge,
        "level_label": level_label,
        "reasons": reasons,
        "needs_clarification": needs_clarification,
        "clarification_prompts": clarification_prompts,
        "image_info": image_info
    }


init_db()

# ==========================================
# ⚙️ 右上角個人化設定列（語言＋字體大小，支援自動偵測與手動切換）
# ==========================================
_, col_top_right = st.columns([8.2, 1.8])
with col_top_right:
    with st.popover(t["pref_btn"], use_container_width=True):
        st.markdown(f"#### {t['pref_title']}")
        st.selectbox(
            t["lang_label"],
            ["自動 (Auto)", "繁體中文", "English", "日本語"],
            key="lang_mode"
        )
        st.selectbox(
            t["font_label"],
            ["自動 (Auto)", "標準 (17px)", "大字 (20px)", "特大字 (23px)"],
            key="font_mode"
        )
        st.caption(t["auto_env_tip"])

# 頂部 Hero 漸層主視覺橫幅
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-title">{t['hero_title']}</div>
    <div class="hero-sub">{t['hero_sub']}</div>
    <div class="hero-tag">{t['hero_tag']}</div>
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
        <div class="stat-label">{t['visitor_label']}</div>
        <div class="stat-value">{st.session_state.user_id}</div>
    </div>
    """, unsafe_allow_html=True)
with col_s2:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">{t['points_label']}</div>
        <div class="stat-value" style="color: #fbbf24;">{st.session_state.user_points} {t['pts_unit']}</div>
    </div>
    """, unsafe_allow_html=True)
with col_s3:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">{t['level_label']}</div>
        <div class="stat-value" style="color: #34d399;">{level_str}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
with st.expander(t["expander_rank"]):
    st.markdown(f"""
    * **訪客專屬代號**：`{st.session_state.user_id}`
    * **累積學習積分**：`{st.session_state.user_points} 點 Coins`
    * **當前資安素養階級**：`{level_str}`
    * **即時同儕防禦排名**：`{rank_str}`
    * **積分獲取攻略**：完成短影音隨堂測驗（`+50 點`/單元）、提交防詐網址／截圖審核通報（`+100 點`/次）、開啟幸運餅乾盲盒（`+30 點`/次）
    """)

st.markdown("---")

st.sidebar.title(t["sidebar_title"])
menu_idx = st.sidebar.radio(
    t["menu_label"],
    range(len(t["menu_items"])),
    format_func=lambda idx: t["menu_items"][idx]
)

with st.sidebar.expander(t["vision_expander"]):
    gemini_vision_key = st.text_input(
        t["vision_key_label"],
        type="password",
        placeholder=t["vision_key_ph"]
    )

# 1. 核心總覽
if menu_idx == 0:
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
        st.markdown("### 🔍 模組二：社群防詐網址與截圖智慧審核牆")
        st.warning("支援網址與現場截圖雙軌分析！自動辨識網站用途與畫面文字，若截圖線索不足還會主動引導補充資訊。")
    with col_c2:
        st.markdown("### 🥠 模組三：Web3 幸運餅乾盲盒開箱")
        st.info("結合抽卡開箱動效與盲盒機制，每位訪客每日享有 3 次抽獎機會，獲得專屬防禦護身符卡片與積分獎勵。")
        st.markdown("### 👥 模組四：動態訪客身分與積分排位")
        st.warning("系統自動隨機生成專屬訪客代號，並根據累積積分動態計算資安防禦素養等級與同儕排位。")

# 2. 短影音學習
elif menu_idx == 1:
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

# 3. 防詐動態牆
elif menu_idx == 2:
    st.header("🔍 社群防詐網址審核與實況截圖留言牆")
    st.write("支援**網址審核**與**截圖直接上傳分析**！就算手邊沒有完整網址，也能直接上傳截圖讓系統解析；若截圖過於模糊或線索不足，系統會主動提示您需要補充哪些資訊。")

    with st.expander("ℹ️ 查看大範圍審核涵蓋項目與指標說明"):
        st.markdown("""
        * **雙軌輸入模式**：可同時輸入網址＋截圖，也可**只上傳截圖（網址留空）**直接進行圖片內容與情境分析。
        * **圖片解析與主動追問機制**：系統會檢查截圖清晰度並萃取畫面文字（或透過側邊欄選填的 Gemini API Key 進行視覺理解）；若畫面線索不足以判斷，會列出具體問題引導補充。
        * **多維度風險指標**：涵蓋政府查詢（`.gov.tw`）、台美股券商、加密貨幣交易所、短網址、仿冒網域與高風險話術比對。
        """)

    with st.form("report_form", clear_on_submit=True):
        st.subheader("🚨 提交網址或截圖進行智慧審核")
        input_url = st.text_input(
            "輸入要審核的網址 (若只有截圖而無完整網址，可留空)：",
            placeholder="例如：https://findbiz.nat.gov.tw/fts/company/03559500（沒有完整網址可不填）"
        )
        uploaded_file = st.file_uploader(
            "上傳詐騙或可疑網頁截圖 (支援 PNG/JPG，可直接針對圖片進行分析)：",
            type=["png", "jpg", "jpeg"]
        )
        input_comment = st.text_area(
            "防詐心得留言 / 補充說明 (若截圖文字較少，建議在此補充對話或平台背景)：",
            placeholder="例如：這張截圖是網路詐騙通報查詢網的 Rustp 交易所案件，標榜 USDT/BTC 合約交易、30秒快速註冊..."
        )

        submitted = st.form_submit_button("🤖 執行網址／截圖智慧審核 (完整分析可賺取 +100 積分)")

        if submitted:
            clean_url = input_url.strip()
            clean_comment = input_comment.strip()

            if not clean_url and uploaded_file is None:
                st.error("⚠️ 請至少輸入「網址」或「上傳一張截圖」其中一項，系統才能幫您分析喔！")
            else:
                url_ok = True
                url_err = ""
                if clean_url:
                    url_ok, url_err = is_valid_url_input(clean_url)

                if not url_ok:
                    st.error(f"⚠️ {url_err}")
                else:
                    saved_image_path = None
                    image_info = None
                    if uploaded_file is not None:
                        img_bytes = uploaded_file.getvalue()
                        ext = os.path.splitext(uploaded_file.name)[1].lower()
                        if ext not in [".png", ".jpg", ".jpeg"]:
                            ext = ".png"
                        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}{ext}"
                        saved_image_path = os.path.join(UPLOAD_DIR, filename)
                        with open(saved_image_path, "wb") as f:
                            f.write(img_bytes)

                        image_info = analyze_uploaded_image(img_bytes, uploaded_file.name, gemini_vision_key)

                    analysis = analyze_url_comprehensive(clean_url, clean_comment, image_info=image_info)
                    st.session_state.last_url_analysis = analysis

                    if not analysis["needs_clarification"]:
                        auto_risk = analysis["badge"]
                        img_note_block = ""
                        if image_info and image_info.get("extracted_text"):
                            preview_txt = image_info["extracted_text"][:220].replace("\n", " ")
                            img_note_block = f"\n\n**[圖片辨識摘要（{image_info['engine_used']}）]** {preview_txt}"

                        detail_comment = (
                            f"{clean_comment if clean_comment else '無額外留言說明。'}"
                            f"{img_note_block}\n\n"
                            f"**[網站／畫面用途介紹]** {analysis['purpose_intro']}\n\n"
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
                    st.rerun()

    if st.session_state.last_url_analysis:
        res = st.session_state.last_url_analysis
        if res.get("needs_clarification"):
            prompts_md = "\n".join(f"  - {p}" for p in res.get("clarification_prompts", []))
            st.warning(
                f"🤔 **截圖資訊目前較難完整判斷，請幫忙多補充一點線索！**\n\n"
                f"• **系統偵測狀態**：{res['badge']}\n\n"
                f"• **為什麼難以判斷 & 需要您補充的內容**：\n{prompts_md}\n\n"
                f"👉 請在上方表單的「補充說明」欄位貼上畫面文字或背景情境後再按一次送出，即可完成精準分析並領取 `+100 Coins`！"
            )
        else:
            img_info = res.get("image_info")
            img_line = ""
            if img_info:
                extracted_preview = (img_info.get("extracted_text") or "已附截圖佐證")[:240]
                img_line = f"\n\n• **圖片分析結果（{img_info['engine_used']}）**：{extracted_preview}"

            st.success(
                f"✅ **最新審核完成（+100 Coins 已入帳）！**\n\n"
                f"• **判斷結果**：{res['badge']}\n\n"
                f"• **這是什麼網站／畫面（用途介紹）**：{res['purpose_intro']}\n\n"
                f"• **領域分類與主網域**：{res['category']}（`{res['reg_domain']}`）"
                f"{img_line}\n\n"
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
            st.error(f"**審核結果狀態：** {risk_badge}\n\n**檢測對象：** `{post['url']}`")
        elif "低風險" in risk_badge or "合法" in risk_badge:
            st.success(f"**審核結果狀態：** {risk_badge}\n\n**檢測對象：** `{post['url']}`")
        else:
            st.warning(f"**審核結果狀態：** {risk_badge}\n\n**檢測對象：** `{post['url']}`")

        st.markdown(f"💬 **使用者留言與分析說明**：\n> {comment_text.replace(chr(10), chr(10) + '> ')}")
        if img_path and os.path.exists(img_path):
            st.image(img_path, caption=f"通報人 {reporter_id} 上傳的現場截圖佐證", use_container_width=True)
        st.markdown("---")

# 4. 幸運餅乾
elif menu_idx == 3:
    st.header(t["cookie_header"])
    st.write(t["cookie_desc"])

    if st.session_state.play_draw_anim and st.session_state.cookie_count > 0 and st.session_state.latest_cookie:
        trigger_full_screen_heartbeat_draw(
            st.session_state.cookie_count,
            st.session_state.latest_cookie
        )
        st.session_state.play_draw_anim = False

    col_g1, col_g2 = st.columns([1.3, 0.7])
    with col_g1:
        remaining = 3 - st.session_state.cookie_count
        st.markdown(t["cookie_台"].format(rem=remaining))

        if remaining > 0:
            if st.button(t["cookie_btn"], use_container_width=True):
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
                st.session_state.play_draw_anim = True
                st.rerun()
        else:
            st.warning(t["cookie_empty_warn"])

        st.markdown("---")
        st.markdown(t["cookie_result_header"])

        if st.session_state.latest_cookie:
            render_cookie_result_card(
                st.session_state.latest_cookie,
                st.session_state.cookie_count,
                label_prefix="🎉 最新開出籤卡"
            )
        else:
            st.info(t["cookie_no_draw"])

        if len(st.session_state.cookie_history) > 1:
            st.markdown(t["cookie_history_header"])
            total_draws = st.session_state.cookie_count
            for idx, item in enumerate(st.session_state.cookie_history[1:], 1):
                draw_num = total_draws - idx
                st.info(f"**第 {draw_num} 次｜{item['icon']} {item['title']}**（{item['tier']}）\n\n{item['desc']}")

    with col_g2:
        st.markdown(t["cookie_pool_header"])
        st.info(t["cookie_pool_body"])

# 5. 團隊分工
elif menu_idx == 4:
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
