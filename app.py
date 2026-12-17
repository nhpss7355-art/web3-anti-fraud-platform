import base64
from datetime import datetime
import hashlib
import html
import io
import json
import os
import random
import re
import sqlite3
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import streamlit as st
import streamlit.components.v1 as components

try:
    from PIL import Image, ImageDraw, ImageFont, ImageStat

    HAS_PIL = True
except ImportError:
    HAS_PIL = False

st.set_page_config(
    page_title="數位資產素養與社群防詐推廣平台",
    page_icon="🛡️",
    layout="wide",
)

DB_PATH = "anti_scam.db"
UPLOAD_DIR = "uploads"
CERT_DIR = "certificates"
ASSET_DIR = "assets"
FONT_CACHE_DIR = ".font_cache"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CERT_DIR, exist_ok=True)
os.makedirs(ASSET_DIR, exist_ok=True)
os.makedirs(FONT_CACHE_DIR, exist_ok=True)

LANG_OPTIONS = {
    "auto": "🌐 自動偵測 (Auto)",
    "zh-TW": "繁體中文",
    "en": "English",
    "ja": "日本語",
    "vi": "Tiếng Việt",
}

CERT_PREFIX = {
    "zh-TW": "學員：",
    "en": "Participant: ",
    "ja": "受講生：",
    "vi": "Học viên: ",
}

# ==========================================
# 🌐 完整多語系字典（繁中 / EN / 日本語 / Tiếng Việt）
# ==========================================
I18N = {
    "zh-TW": {
        "hero_title": "🛡️ 數位資產素養與社群防詐推廣平台",
        "hero_sub": "結合 10 關視覺化防詐短片微學習、多維度識詐引擎與階級成就證照兌換之新興互動生態系",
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
            "🎬 短影音微學習專區 (10關)",
            "🔍 防詐網址審核與留言牆",
            "🥠 幸運餅乾盲盒開箱",
            "🎓 積分兌換證照中心",
            "👥 團隊成員與 WBS 分工",
        ],
        "vision_expander": "⚙️ 進階視覺辨識設定（選填）",
        "vision_key_label": "Gemini API Key（啟用 AI 看圖識詐）：",
        "vision_key_ph": "選填，未填仍可使用本機 OCR 與關鍵字分析",
        "overview_header": "🏠 新興數位資產素養平台設計與教育核心總覽",
        "overview_intro": "本專題針對大專院校學生與青年世代，打造兼具**「數位資產素養教育」**、**「10 關視覺化防詐短片微學習」**、**「社群同儕防詐互助」**與**「階級成就證照兌換」**的 Web3 資安教育生態系。",
        "overview_essay_title": "📖 深度專論：現代青年如何使用新興數位資產與建立素養？",
        "overview_essay_body": (
            "在 Web3、區塊鏈與去中心化金融（DeFi）迅速發展的時代，現代青年世代參與和使用新興數位資產的模式已高度多樣化：\n"
            "* **多元應用參與**：青年族群普遍透過加密貨幣與穩定幣（如 USDT）進行跨境理財、參與 NFT 數位收藏品鑄造、體驗去中心化金融（DeFi）質押挖礦，或透過 Discord / Telegram 參與各類社群空投（Airdrop）活動。\n"
            "* **資安自主與風險**：個人享有完全自主管理資產的權利（Self-Sovereignty），但這也伴隨著絕對的個人資安責任。在傳統集中式金融（CeFi）中，如銀行帳戶遭盜領可透過客服凍結；但在區塊鏈上，交易一旦透過私鑰簽章送出即**絕對不可逆（Irreversibility）**。\n\n"
            "因此，本專題將「數位資產素養」深化拆解為以下三大核心防禦構面："
        ),
        "p1_title": "🧠 **1. 技術認知構面 (Technical)**",
        "p1_body": "\n\n* **核心內涵**：理解區塊鏈底層心智模型、公私鑰加密原理。\n* **防禦重點**：明確區分冷熱錢包管理差異，牢記「助記詞/私鑰絕對不上雲端」之鐵律。",
        "p2_title": "🛡️ **2. 風險防護構面 (Protection)**",
        "p2_body": "\n\n* **核心內涵**：落實零信任（Zero Trust）原則。\n* **防禦重點**：識別釣魚網站（Punycode 網域偽造）、假空投誘餌與 Permit2 無限授權合約陷阱。",
        "p3_title": "🤝 **3. 資訊審核構面 (Verification)**",
        "p3_body": "\n\n* **核心內涵**：運用群眾智慧與同儕審查（Peer Verification）。\n* **防禦重點**：透過白名單與鏈上數據交叉核查，聯手建構去中心化防詐警報網。",
        "video_header": "🎬 短影音微學習與隨堂測驗專區（共 10 關）",
        "video_desc": "每一關都有專屬的**易懂防詐短片**（自動分鏡播放＋進度條＋可點選切換段落／暫停／重播）與**隨堂測驗**，答對即可領取 **+50 Coins** 並解鎖下一關！",
        "video_map_title": "🗺️ 10 關闖關地圖（點擊可自由切換關卡）",
        "video_concept_prefix": "💡 <b>核心防詐觀念：</b>",
        "video_player_tag": "易懂防詐短片",
        "video_pause": "⏸ 暫停",
        "video_resume": "▶ 繼續",
        "video_replay": "🔁 重播",
        "video_passed_msg": "✅ **【本關測驗已通關】** ",
        "video_next_prefix": "➡️ 前往下一題（第 ",
        "video_all_done": "🏆 **太棒了！您已經完成全部 10 關短影音微學習闖關（共 500 Coins）！** 快去「積分兌換證照中心」領取專屬證照吧！",
        "video_choose_label": "請選擇您的答案：",
        "video_submit_btn": "🚀 提交答案（答對賺取 +50 Coins）",
        "video_wrong_msg": "❌ **差一點就對了！** 再看一眼上方的防詐短片重點與核心觀念，你一定可以守住防線！",
        "video_dash_title": "### 📊 10 關闖關進度儀表板",
        "video_dash_metric": "🏆 已解鎖通關單元數",
        "video_dash_unit": " 關",
        "video_dash_info": "🧠 **10 關防詐短片與測驗說明**：\n\n• **10 題全覆蓋**：涵蓋假投資群組、助記詞保護、假空投、Permit2 授權、仿冒網域、假客服、資金盤、假交友、分層錢包與查證通報。\n\n• **簡單易懂分鏡短片**：每題都用「情境 → 風險 → 做法 → 口訣」4 段自動播放，支援點選進度條跳段、暫停與重播。",
        "cookie_header": "🥠 Lucky Cookie - 資安幸運餅乾盲盒開箱",
        "cookie_desc": "按下抽獎後全螢幕會進入心跳脈動等待氛圍，隨後在同一個全螢幕視窗直接滿版彈出抽中卡片；收下卡片後下方也會保留紀錄，可隨時再抽下一發！每位訪客每日享有 **3 次** 機會，每次可得 **+30 Coins**。",
        "cookie_station": "🎁 盲盒抽卡台（今日剩餘開箱次數：`{rem} / 3` 次）",
        "cookie_btn": "🥠⚡ 啟動心跳抽獎！（+30 Coins）",
        "cookie_empty_warn": "🔒 您今日的 3 次幸運餅乾盲盒額度已全部開啟完畢，明天再來試試手氣吧！",
        "cookie_result_header": "📜 開獎結果與抽籤紀錄區",
        "cookie_no_draw": "👇 尚未抽獎，點擊上方「啟動心跳抽獎」後，開獎結果會先全螢幕彈出再列在這裡！",
        "cookie_history_header": "🗂️ 歷史抽出紀錄（由新到舊）：",
        "cookie_pool_header": "🏆 盲盒獎池與機制說明",
        "cookie_pool_body": (
            "* **每日抽卡額度**：每位訪客每日限開 **3 次** 盲盒，每次必得 **+30 Coins** 學習積分。\n"
            "* **兩段式全螢幕開獎**：先全螢幕心跳脈動震動，接著在同一個全螢幕直接滿版彈出抽中卡片，點「收下卡片」回到頁面並保留下方紀錄。\n"
            "* **卡片陣容**：涵蓋 SSR 金卡、SR 翡翠卡與 R 星耀卡防詐增益卡。"
        ),
        "cert_header": "🎓 積分兌換階級成就證照中心",
        "cert_desc_top": "四階證照底圖皆已備妥於系統中，您目前擁有 **{pts} Coins**！積分達標後即可兌換解鎖；解鎖後可先檢視證照，下載時可自行填寫名字（顯示為 `學員：名字`），留空則維持原圖。",
        "cert_name_label": "✍️ 證照顯示姓名／暱稱：",
        "cert_cost_label": "需",
        "cert_redeemed_badge": "✅ 已兌換解鎖",
        "cert_redeem_btn": "🏅 兌換解鎖 (-{cost} Coins)",
        "cert_need_more": "🔒 還差 {diff} Coins",
        "cert_dl_btn": "⬇️ 下載 {name} 高畫質 PNG",
        "team_header": "👥 專題團隊成員與 WBS 分工",
        "team_body": (
            "* **指導老師**：杜建志 老師\n"
            "* **執行單位**：元培醫事科技大學 資訊管理系 (115學年度)\n"
            "* **團隊成員與職責分工**：\n"
            "  1. **林俊磊** (學號：1121408006，電話：0908586559) — 專題總籌、需求分析與防詐指標設定\n"
            "  2. **吳品毅** (學號：1121408004，電話：0905486080) — 系統介面與影音企劃\n"
            "  3. **林建愷** (學號：1121408005，電話：0976230162) — 社群防詐動態牆與同儕驗證機制設計\n"
            "  4. **楊杰斯** (學號：1121408026，電話：0975399476) — 官網與互動模擬系統實作"
        ),
    },
    "en": {
        "hero_title": "🛡️ Digital Asset Literacy & Anti-Scam Platform",
        "hero_sub": "10-Stage Visual Anti-Scam Micro-Videos, Scam Detection Engine & Tiered Certificates",
        "hero_tag": "🎓 Yuanpei University Dept. of Information Management Capstone ｜ Advisor: Chien-Chih Tu ｜ Team: Chun-Lei Lin, Pin-Yi Wu, Chien-Kai Lin, Chieh-Szu Yang",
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
            "🎬 Micro-Learning Videos (10)",
            "🔍 URL & Screenshot Scanner",
            "🥠 Lucky Cookie Gacha",
            "🎓 Redeem Certificates",
            "👥 Team & WBS Roles",
        ],
        "vision_expander": "⚙️ Vision AI Settings (Optional)",
        "vision_key_label": "Gemini API Key (Image Scam Analysis):",
        "vision_key_ph": "Optional; falls back to local OCR & rules",
        "overview_header": "🏠 Digital Asset Literacy & Anti-Scam Ecosystem Overview",
        "overview_intro": "Designed for university students and young adults, this platform combines **Digital Asset Literacy**, **10-Stage Visual Anti-Scam Micro-Videos**, **Community Scam Verification**, and **Tiered Achievement Certificates**.",
        "overview_essay_title": "📖 Deep Dive: How Youth Engage with Digital Assets & Build Security Literacy",
        "overview_essay_body": (
            "As Web3, blockchains, and decentralized finance (DeFi) evolve, young users participate in digital assets in diverse ways:\n"
            "* **Diverse Participation**: Students and young adults use cryptocurrencies and stablecoins (such as USDT) for cross-border transfers, mint NFTs, explore DeFi yield farming, or join Discord and Telegram airdrop campaigns.\n"
            "* **Self-Custody vs. Irreversibility**: Self-sovereignty grants full control over assets, but also full security responsibility. Unlike centralized banks where fraudulent transfers may be frozen, signed blockchain transactions are **irreversible**.\n\n"
            "This platform structures digital asset literacy into three core defense pillars:"
        ),
        "p1_title": "🧠 **1. Technical Literacy (Technical)**",
        "p1_body": "\n\n* **Core Concept**: Understand blockchain mental models and public/private key cryptography.\n* **Key Defense**: Separate hot and cold wallets, and never upload seed phrases or private keys to cloud storage.",
        "p2_title": "🛡️ **2. Risk Protection (Protection)**",
        "p2_body": "\n\n* **Core Concept**: Practice Zero Trust security habits.\n* **Key Defense**: Spot phishing domains (Punycode lookalikes), fake airdrop lures, and unlimited Permit2 token approvals.",
        "p3_title": "🤝 **3. Information Verification (Verification)**",
        "p3_body": "\n\n* **Core Concept**: Combine collective intelligence with peer review.\n* **Key Defense**: Cross-check official domains and community reports to build a shared anti-scam alert wall.",
        "video_header": "🎬 Micro-Learning Videos & Quizzes (10 Stages)",
        "video_desc": "Each stage features an **easy-to-follow visual anti-scam clip** (auto-playing scenes, progress bar, step jump, pause & replay) plus a **quiz** worth **+50 Coins**!",
        "video_map_title": "🗺️ 10-Stage Map (Click any stage to switch)",
        "video_concept_prefix": "💡 <b>Key Anti-Scam Concept:</b>",
        "video_player_tag": "Anti-Scam Clip",
        "video_pause": "⏸ Pause",
        "video_resume": "▶ Resume",
        "video_replay": "🔁 Replay",
        "video_passed_msg": "✅ **【Stage Cleared】** ",
        "video_next_prefix": "➡️ Next Stage (Stage ",
        "video_all_done": "🏆 **Awesome! You have cleared all 10 stages (up to 500 Coins)!** Visit 'Redeem Certificates' to claim your badge.",
        "video_choose_label": "Choose your answer:",
        "video_submit_btn": "🚀 Submit Answer (+50 Coins)",
        "video_wrong_msg": "❌ **Not quite!** Review the clip steps and key concept above and try again.",
        "video_dash_title": "### 📊 10-Stage Progress Dashboard",
        "video_dash_metric": "🏆 Stages Cleared",
        "video_dash_unit": " / 10",
        "video_dash_info": "🧠 **10-Stage Video & Quiz Guide**:\n\n• **10 Topics Covered**: Fake investment groups, seed phrase cloud risks, fake airdrops, Permit2 approvals, lookalike domains, fake support, Ponzi schemes, romance-investment scams, wallet tiering, and verification.\n\n• **4-Scene Visual Clips**: Each clip walks through Scenario → Risk → Action → Rule of Thumb automatically.",
        "cookie_header": "🥠 Lucky Cookie - Cyber Defense Gacha",
        "cookie_desc": "Starts with a full-screen heartbeat anticipation phase, then reveals your drawn card full-screen in the same overlay before settling into history below! Up to **3 draws/day**, **+30 Coins** each.",
        "cookie_station": "🎁 Gacha Machine (Draws left today: `{rem} / 3`)",
        "cookie_btn": "🥠⚡ Start Heartbeat Draw! (+30 Coins)",
        "cookie_empty_warn": "🔒 You've used all 3 Lucky Cookie draws for today. Come back tomorrow!",
        "cookie_result_header": "📜 Draw Results & History",
        "cookie_no_draw": "👇 No draws yet. Click 'Start Heartbeat Draw' above to see the full-screen reveal!",
        "cookie_history_header": "🗂️ Previous Draws (Newest First):",
        "cookie_pool_header": "🏆 Gacha Pool & Rules",
        "cookie_pool_body": (
            "* **Daily Limit**: Up to **3 draws** per visitor per day, **+30 Coins** per draw.\n"
            "* **Two-Stage Full-Screen Reveal**: Heartbeat wait first, then full-screen card pop-up in the same overlay.\n"
            "* **Card Tiers**: SSR Gold, SR Emerald & R Starlight defense cards."
        ),
        "cert_header": "🎓 Tiered Anti-Scam Certificate Center",
        "cert_desc_top": "All 4 certificate templates are pre-staged in the app. You currently have **{pts} Coins**! Unlock tiers once you reach the required coins, inspect your certificate, and optionally enter a name when downloading.",
        "cert_name_label": "✍️ Name / Nickname on Certificate:",
        "cert_cost_label": "Cost",
        "cert_redeemed_badge": "✅ Unlocked",
        "cert_redeem_btn": "🏅 Unlock (-{cost} Coins)",
        "cert_need_more": "🔒 Need {diff} more Coins",
        "cert_dl_btn": "⬇️ Download {name} (PNG)",
        "team_header": "👥 Capstone Team & WBS Roles",
        "team_body": (
            "* **Advisor**: Prof. Chien-Chih Tu\n"
            "* **Affiliation**: Dept. of Information Management, Yuanpei University of Medical Technology (AY 115)\n"
            "* **Team Members & Roles**:\n"
            "  1. **Chun-Lei Lin** (ID: 1121408006) — Project Lead, Requirements & Anti-Scam Metrics\n"
            "  2. **Pin-Yi Wu** (ID: 1121408004) — UI Design & Video Storyboarding\n"
            "  3. **Chien-Kai Lin** (ID: 1121408005) — Anti-Scam Wall & Peer Verification Design\n"
            "  4. **Chieh-Szu Yang** (ID: 1121408026) — Web Portal & Interactive Simulation Implementation"
        ),
    },
    "ja": {
        "hero_title": "🛡️ デジタル資産リテラシー＆詐欺対策プラットフォーム",
        "hero_sub": "全10問ビジュアル動画マイクロ学習×詐欺検知×段階別認定証ダウンロード",
        "hero_tag": "🎓 元培医事科技大学 情報管理学科 卒業制作 ｜ 指導教員：杜建志 ｜ メンバー：林俊磊、呉品毅、林建愷、楊杰斯",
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
            "🎬 ショート動画マイクロ学習 (10)",
            "🔍 URL・スクショ詐欺判定",
            "🥠 フォーチュンクッキーガチャ",
            "🎓 コインで認定証を獲得",
            "👥 チーム構成とWBS分担",
        ],
        "vision_expander": "⚙️ 画像解析AI設定（任意）",
        "vision_key_label": "Gemini API Key（画像から詐欺判定）：",
        "vision_key_ph": "任意（未入力でもローカル解析が動作）",
        "overview_header": "🏠 デジタル資産リテラシー＆詐欺対策エコシステム概要",
        "overview_intro": "大学生や若年層向けに、**デジタル資産リテラシー教育**、**全10問ビジュアル動画マイクロ学習**、**コミュニティ詐欺検証**、**段階別認定証**を統合したプラットフォームです。",
        "overview_essay_title": "📖 解説：若年層はどのようにデジタル資産を使い、リテラシーを高めるべきか？",
        "overview_essay_body": (
            "Web3 やブロックチェーン、DeFi の広がりとともに、若年層のデジタル資産活用も多様化しています：\n"
            "* **多様な参加形態**：暗号資産やステーブルコイン（USDT など）の送金・運用、NFT 発行、DeFi 参加、Discord／Telegram のエアドロップ企画など。\n"
            "* **自己管理と不可逆性**：自己管理（Self-Sovereignty）は自由度が高い一方、秘密鍵や署名の責任も自身にあります。銀行と異なり、ブロックチェーン上の署名は**取り消せない（不可逆）**性質を持ちます。\n\n"
            "本システムではリテラシーを 3 つの柱で整理しています："
        ),
        "p1_title": "🧠 **1. 技術リテラシー (Technical)**",
        "p1_body": "\n\n* **要点**：ブロックチェーンの基本モデルと公開鍵・秘密鍵暗号を理解する。\n* **対策**：ホット／コールドウォレットを区別し、シードフレーズをクラウドに保存しない。",
        "p2_title": "🛡️ **2. リスク防衛 (Protection)**",
        "p2_body": "\n\n* **要点**：ゼロトラスト（Zero Trust）の姿勢を持つ。\n* **対策**：偽ドメイン（Punycode 類似文字）、偽エアドロップ、無制限 Permit2 承認を見抜く。",
        "p3_title": "🤝 **3. 情報検証 (Verification)**",
        "p3_body": "\n\n* **要点**：集合知と相互確認（Peer Verification）を活用する。\n* **対策**：公式ドメインや通報事例を照合し、被害を未然に防ぐ。",
        "video_header": "🎬 ショート動画マイクロ学習＆クイズ（全10問）",
        "video_desc": "各ステージに**わかりやすい詐欺対策アニメクリップ**（自動再生・進捗バー・一時停止・リプレイ）と**クイズ**を用意。正解で **+50 Coins** 獲得！",
        "video_map_title": "🗺️ 全10ステージマップ（クリックで切替）",
        "video_concept_prefix": "💡 <b>重要ポイント：</b>",
        "video_player_tag": "対策クリップ",
        "video_pause": "⏸ 一時停止",
        "video_resume": "▶ 再開",
        "video_replay": "🔁 リプレイ",
        "video_passed_msg": "✅ **【クリア済み】** ",
        "video_next_prefix": "➡️ 次の問題（第 ",
        "video_all_done": "🏆 **全10ステージクリアおめでとうございます（最大500 Coins）！** 認定証センターから認定証をダウンロードしましょう。",
        "video_choose_label": "回答を選択してください：",
        "video_submit_btn": "🚀 回答を送信（+50 Coins）",
        "video_wrong_msg": "❌ **おしい！** 上のクリップと重要ポイントをもう一度確認して再挑戦しましょう。",
        "video_dash_title": "### 📊 進捗ダッシュボード",
        "video_dash_metric": "🏆 クリア済みステージ",
        "video_dash_unit": " / 10",
        "video_dash_info": "🧠 **全10問クリップ＆クイズ案内**：\n\n• **10テーマ網羅**：偽投資グループ、シードフレーズのクラウド危険性、偽エアドロップ、Permit2 承認、類似ドメイン、偽サポート、ポンジスキーム、ロマンス投資詐欺、ウォレット階層管理、通報確認。\n\n• **4ステップ構成**：状況 → リスク → 行動 → 合言葉の順で自動再生します。",
        "cookie_header": "🥠 Lucky Cookie - セキュリティ開運ガチャ",
        "cookie_desc": "全画面の鼓動演出のあと、同じ全画面オーバーレイのまま当選カードがポップアップ表示され、閉じると下部の履歴にも残ります（1日 **3回** まで、毎回 **+30 Coins**）。",
        "cookie_station": "🎁 ガチャ台（本日の残り回数：`{rem} / 3` 回）",
        "cookie_btn": "🥠⚡ ハートビート抽選スタート！（+30 Coins）",
        "cookie_empty_warn": "🔒 本日の幸運クッキー（3回）はすべて開封済みです。また明日お試しください！",
        "cookie_result_header": "📜 抽選結果と履歴エリア",
        "cookie_no_draw": "👇 まだ引いていません。上のボタンを押すと全画面演出のあとに表示されます！",
        "cookie_history_header": "🗂️ 過去の抽選履歴（新しい順）：",
        "cookie_pool_header": "🏆 ガチャラインナップとルール",
        "cookie_pool_body": (
            "* **1日の上限**：1日 **3回** まで開封可能、毎回 **+30 Coins** 獲得。\n"
            "* **2段階フルスクリーン演出**：鼓動待機から同じ全画面のまま当選カードへ切替。\n"
            "* **カード種類**：SSRゴールド、SRエメラルド、Rスターライトの防御カード。"
        ),
        "cert_header": "🎓 コイン交換・段階別認定証センター",
        "cert_desc_top": "4段階の認定証画像はあらかじめ用意されています。現在の所持コインは **{pts} Coins** です！コインが足りたら交換解鎖し、ダウンロード時に氏名を入力するとPNGを保存できます。",
        "cert_name_label": "✍️ 認定証に表示する氏名・ニックネーム：",
        "cert_cost_label": "必要コイン",
        "cert_redeemed_badge": "✅ 獲得済み",
        "cert_redeem_btn": "🏅 交換して解鎖 (-{cost} Coins)",
        "cert_need_more": "🔒 あと {diff} Coins 必要",
        "cert_dl_btn": "⬇️ {name} を PNG ダウンロード",
        "team_header": "👥 チームメンバーとWBS分担",
        "team_body": (
            "* **指導教員**：杜建志 先生\n"
            "* **所属**：元培医事科技大学 情報管理学科 (115学年度)\n"
            "* **メンバーと担当**：\n"
            "  1. **林俊磊** (学籍番号：1121408006) — 全体統括・要件定義・詐欺指標設計\n"
            "  2. **呉品毅** (学籍番号：1121408004) — UIデザイン・動画企画\n"
            "  3. **林建愷** (学籍番号：1121408005) — 詐欺対策ウォール・相互検証設計\n"
            "  4. **楊杰斯** (学籍番号：1121408026) — ウェブサイト・インタラクティブ実装"
        ),
    },
    "vi": {
        "hero_title": "🛡️ Nền tảng Kiến thức Tài sản Số & Chống Lừa đảo",
        "hero_sub": "10 chặng video vi mô trực quan, bộ lọc nhận diện lừa đảo & chứng chỉ theo cấp độ",
        "hero_tag": "🎓 Đồ án tốt nghiệp ngành Quản trị Thông tin, ĐH Y tế Nguyên Bồi (115) ｜ GVHD: Đỗ Kiến Chí ｜ Nhóm: Lâm Tuấn Lỗi, Ngô Phẩm Nghị, Lâm Kiến Khải, Dương Kiệt Tư",
        "pref_btn": "⚙️ Tùy chỉnh",
        "pref_title": "Cài đặt cá nhân hóa",
        "lang_label": "🌐 Ngôn ngữ (Tự động / Thủ công)",
        "font_label": "🔠 Cỡ chữ (Tự động / Thủ công)",
        "auto_env_tip": "💡 Chế độ Tự động thích ứng theo ngôn ngữ trình duyệt và màn hình; bạn cũng có thể chọn thủ công bất cứ lúc nào.",
        "visitor_label": "👤 Mã khách truy cập",
        "points_label": "⭐ Xu học tập (Coins)",
        "level_label": "🛡️ Cấp độ phòng vệ",
        "pts_unit": "điểm",
        "expander_rank": "📊 [Mở rộng] Xem cấp độ phòng vệ, xếp hạng & cách nhận xu",
        "sidebar_title": "🧭 Chức năng nền tảng",
        "menu_label": "Chọn khu vực tương tác:",
        "menu_items": [
            "🏠 Tổng quan & Kiến thức tài sản số",
            "🎬 Video vi mô (10 chặng)",
            "🔍 Kiểm tra URL & Ảnh chụp",
            "🥠 Vòng quay Bánh quy may mắn",
            "🎓 Đổi xu lấy Chứng chỉ",
            "👥 Thành viên & Phân công WBS",
        ],
        "vision_expander": "⚙️ Cài đặt AI nhận diện ảnh (Tùy chọn)",
        "vision_key_label": "Gemini API Key (Phân tích ảnh lừa đảo):",
        "vision_key_ph": "Tùy chọn; vẫn dùng OCR & quy tắc cục bộ nếu để trống",
        "overview_header": "🏠 Tổng quan Thiết kế & Giáo dục Kiến thức Tài sản Số",
        "overview_intro": "Dành cho sinh viên và người trẻ, nền tảng kết hợp **Kiến thức tài sản số**, **10 chặng video vi mô trực quan**, **Cộng đồng cảnh giác lừa đảo** và **Chứng chỉ thành tích theo cấp bậc**.",
        "overview_essay_title": "📖 Chuyên luận: Người trẻ sử dụng tài sản số và xây dựng năng lực bảo mật thế nào?",
        "overview_essay_body": (
            "Khi Web3, blockchain và tài chính phi tập trung (DeFi) phát triển nhanh chóng, cách người trẻ tiếp cận tài sản số ngày càng đa dạng:\n"
            "* **Tham gia đa dạng**: Sinh viên và giới trẻ dùng tiền mã hóa và stablecoin (như USDT) để giao dịch xuyên biên giới, đúc NFT, trải nghiệm DeFi hoặc tham gia airdrop trên Discord / Telegram.\n"
            "* **Tự chủ tài sản & Tính bất khả nghịch**: Tự lưu ký mang lại quyền kiểm soát hoàn toàn nhưng đi kèm trách nhiệm bảo mật tuyệt đối. Khác với ngân hàng truyền thống có thể hỗ trợ phong tỏa giao dịch, giao dịch ký trên blockchain là **không thể đảo ngược**.\n\n"
            "Nền tảng chia kiến thức tài sản số thành ba trụ cột phòng vệ cốt lõi:"
        ),
        "p1_title": "🧠 **1. Nhận thức kỹ thuật (Technical)**",
        "p1_body": "\n\n* **Cốt lõi**: Hiểu mô hình blockchain và mã hóa khóa công khai / khóa riêng tư.\n* **Trọng tâm**: Phân biệt ví nóng và ví lạnh; tuyệt đối không lưu cụm từ khôi phục (seed phrase) lên đám mây.",
        "p2_title": "🛡️ **2. Phòng vệ rủi ro (Protection)**",
        "p2_body": "\n\n* **Cốt lõi**: Thực hành nguyên tắc Zero Trust (Không tin cậy mặc định).\n* **Trọng tâm**: Nhận diện tên miền giả mạo (Punycode), bẫy airdrop giả và cấp quyền Permit2 không giới hạn.",
        "p3_title": "🤝 **3. Kiểm chứng thông tin (Verification)**",
        "p3_body": "\n\n* **Cốt lõi**: Kết hợp trí tuệ cộng đồng và kiểm chứng chéo (Peer Verification).\n* **Trọng tâm**: Đối chiếu kênh chính thức và dữ liệu on-chain để xây dựng mạng lưới cảnh báo sớm.",
        "video_header": "🎬 Video vi mô & Trắc nghiệm nhanh (10 chặng)",
        "video_desc": "Mỗi chặng có **clip chống lừa đảo trực quan** (tự chạy từng bước, thanh tiến trình, chọn bước/tạm dừng/phát lại) và **câu hỏi trắc nghiệm** nhận **+50 Coins**!",
        "video_map_title": "🗺️ Bản đồ 10 chặng (Nhấn để chuyển chặng)",
        "video_concept_prefix": "💡 <b>Khái niệm chống lừa đảo cốt lõi:</b>",
        "video_player_tag": "Clip chống lừa đảo",
        "video_pause": "⏸ Tạm dừng",
        "video_resume": "▶ Tiếp tục",
        "video_replay": "🔁 Phát lại",
        "video_passed_msg": "✅ **【Đã vượt qua chặng】** ",
        "video_next_prefix": "➡️ Sang chặng tiếp theo (Chặng ",
        "video_all_done": "🏆 **Tuyệt vời! Bạn đã hoàn thành cả 10 chặng (tối đa 500 Coins)!** Hãy sang 'Đổi xu lấy Chứng chỉ' để nhận chứng chỉ nhé.",
        "video_choose_label": "Chọn đáp án của bạn:",
        "video_submit_btn": "🚀 Gửi đáp án (+50 Coins)",
        "video_wrong_msg": "❌ **Chưa đúng rồi!** Xem lại các bước trong clip và khái niệm cốt lõi phía trên rồi thử lại nhé.",
        "video_dash_title": "### 📊 Bảng tiến độ 10 chặng",
        "video_dash_metric": "🏆 Số chặng đã hoàn thành",
        "video_dash_unit": " / 10",
        "video_dash_info": "🧠 **Hướng dẫn 10 chặng Video & Trắc nghiệm**:\n\n• **Bao phủ 10 chủ đề**: Nhóm đầu tư cam kết lợi nhuận, rủi ro lưu seed phrase trên đám mây, airdrop giả, cấp quyền Permit2, tên miền giống nhau, hỗ trợ giả mạo, mô hình đa cấp/Ponzi, lừa đảo tình cảm-đầu tư, phân tầng ví và kiểm chứng báo cáo.\n\n• **4 bước trực quan**: Tự động chạy theo thứ tự Tình huống → Rủi ro → Hành động → Khẩu quyết.",
        "cookie_header": "🥠 Lucky Cookie - Vòng quay Bánh quy may mắn",
        "cookie_desc": "Bắt đầu bằng hiệu ứng nhịp đập toàn màn hình, sau đó lật thẻ trúng thưởng ngay trên cùng lớp phủ toàn màn hình rồi lưu vào lịch sử bên dưới! Tối đa **3 lượt/ngày**, mỗi lượt **+30 Coins**.",
        "cookie_station": "🎁 Bệ quay may mắn (Lượt còn lại hôm nay: `{rem} / 3`)",
        "cookie_btn": "🥠⚡ Bắt đầu quay nhịp đập! (+30 Coins)",
        "cookie_empty_warn": "🔒 Bạn đã dùng hết 3 lượt Bánh quy may mắn hôm nay. Hẹn gặp lại vào ngày mai!",
        "cookie_result_header": "📜 Kết quả & Lịch sử quay",
        "cookie_no_draw": "👇 Chưa có lượt quay nào. Nhấn nút phía trên để trải nghiệm hiệu ứng toàn màn hình!",
        "cookie_history_header": "🗂️ Lịch sử đã quay (Mới nhất trước):",
        "cookie_pool_header": "🏆 Danh sách thẻ & Thể lệ",
        "cookie_pool_body": (
            "* **Giới hạn mỗi ngày**: Tối đa **3 lượt** mỗi khách/ngày, nhận **+30 Coins** mỗi lượt.\n"
            "* **Mở thưởng toàn màn hình 2 bước**: Nhịp đập chờ đợi trước, sau đó hiện thẻ ngay trên cùng màn hình.\n"
            "* **Hệ thẻ**: Bao gồm các thẻ tăng cường phòng vệ SSR Vàng, SR Ngọc lục bảo và R Ánh sao."
        ),
        "cert_header": "🎓 Trung tâm Đổi xu lấy Chứng chỉ Thành tích",
        "cert_desc_top": "4 mẫu chứng chỉ đã được chuẩn bị sẵn. Bạn hiện có **{pts} Coins**! Đủ xu là có thể đổi mở khóa; khi tải về bạn có thể tự nhập tên (hiển thị dạng `學員：名字`) hoặc để trống giữ nguyên bản.",
        "cert_name_label": "✍️ Tên / Biệt danh trên chứng chỉ:",
        "cert_cost_label": "Cần",
        "cert_redeemed_badge": "✅ Đã mở khóa",
        "cert_redeem_btn": "🏅 Đổi mở khóa (-{cost} Coins)",
        "cert_need_more": "🔒 Còn thiếu {diff} Coins",
        "cert_dl_btn": "⬇️ Tải {name} (PNG)",
        "team_header": "👥 Thành viên nhóm & Phân công WBS",
        "team_body": (
            "* **Giảng viên hướng dẫn**: Thầy Đỗ Kiến Chí\n"
            "* **Đơn vị thực hiện**: Khoa Quản trị Thông tin, ĐH Y tế Nguyên Bồi (Năm học 115)\n"
            "* **Thành viên & Vai trò**:\n"
            "  1. **Lâm Tuấn Lỗi** (MSSV: 1121408006) — Điều phối chung, phân tích yêu cầu & chỉ số chống lừa đảo\n"
            "  2. **Ngô Phẩm Nghị** (MSSV: 1121408004) — Thiết kế giao diện & kịch bản video\n"
            "  3. **Lâm Kiến Khải** (MSSV: 1121408005) — Tường cảnh giác cộng đồng & cơ chế kiểm chứng đồng đẳng\n"
            "  4. **Dương Kiệt Tư** (MSSV: 1121408026) — Xây dựng cổng thông tin & hệ thống mô phỏng tương tác"
        ),
    },
}

# ==========================================
# 🥠 幸運餅乾多語系獎池
# ==========================================
FORTUNE_CARDS = [
    {
        "tier": "SSR ★★★★★",
        "icon": "🌟",
        "grad": "linear-gradient(135deg, #b45309 0%, #f59e0b 55%, #ea580c 100%)",
        "glow": "rgba(245, 158, 11, 0.55)",
        "title": {
            "zh-TW": "【SSR】防詐護盾 +100%",
            "en": "【SSR】Shield +100%",
            "ja": "【SSR】詐欺ガード +100%",
            "vi": "【SSR】Khiên chống lừa +100%",
        },
        "buff": {
            "zh-TW": "增益：+30 Coins",
            "en": "Buff: +30 Coins",
            "ja": "効果：+30 Coins",
            "vi": "Hiệu ứng: +30 Coins",
        },
        "desc": {
            "zh-TW": "穩賺不賠、內線飆股與假空投都別輕信，先查證再行動！",
            "en": "Stay sharp against guaranteed-profit & fake airdrop traps!",
            "ja": "「絶対儲かる」や偽エアドロップに惑わされず、まず確認しましょう！",
            "vi": "Không tin nhẹ dạ vào lời hứa lãi chắc chắn hay airdrop giả—hãy kiểm chứng trước khi thao tác!",
        },
    },
    {
        "tier": "SR ★★★★☆",
        "icon": "🍀",
        "grad": "linear-gradient(135deg, #065f46 0%, #10b981 55%, #0d9488 100%)",
        "glow": "rgba(16, 185, 129, 0.5)",
        "title": {
            "zh-TW": "【SR】空投雷達 +85%",
            "en": "【SR】Airdrop Radar +85%",
            "ja": "【SR】エアドロップレーダー +85%",
            "vi": "【SR】Radar Airdrop +85%",
        },
        "buff": {
            "zh-TW": "增益：+30 Coins",
            "en": "Buff: +30 Coins",
            "ja": "効果：+30 Coins",
            "vi": "Hiệu ứng: +30 Coins",
        },
        "desc": {
            "zh-TW": "陌生私訊送空投先懷疑，回官方公告管道核對後再連接錢包！",
            "en": "Always verify official channels before connecting a wallet!",
            "ja": "見知らぬDMの案内はすぐ開かず、公式告知で確認してから操作しましょう！",
            "vi": "Nghi ngờ tin nhắn riêng tặng airdrop lạ và đối chiếu kênh chính thức trước khi nối ví!",
        },
    },
    {
        "tier": "SR ★★★★☆",
        "icon": "🎯",
        "grad": "linear-gradient(135deg, #047857 0%, #34d399 55%, #059669 100%)",
        "glow": "rgba(52, 211, 153, 0.5)",
        "title": {
            "zh-TW": "【SR】離線金鑰守護 +90%",
            "en": "【SR】Offline Key Guard +90%",
            "ja": "【SR】オフライン鍵ガード +90%",
            "vi": "【SR】Giữ khóa ngoại tuyến +90%",
        },
        "buff": {
            "zh-TW": "增益：+30 Coins",
            "en": "Buff: +30 Coins",
            "ja": "効果：+30 Coins",
            "vi": "Hiệu ứng: +30 Coins",
        },
        "desc": {
            "zh-TW": "助記詞與私鑰絕對不上雲端、不拍照存相簿、不交給任何人！",
            "en": "Keep seed phrases offline and never in cloud photo rolls!",
            "ja": "シードフレーズや秘密鍵はクラウドや写真に保存せず、安全に管理しましょう！",
            "vi": "Không lưu seed phrase hay khóa riêng tư lên đám mây, ảnh chụp màn hình hay chia sẻ cho ai!",
        },
    },
    {
        "tier": "R ★★★☆☆",
        "icon": "💡",
        "grad": "linear-gradient(135deg, #3730a3 0%, #6366f1 55%, #8b5cf6 100%)",
        "glow": "rgba(99, 102, 241, 0.5)",
        "title": {
            "zh-TW": "【R】授權額度檢查 +70%",
            "en": "【R】Approval Check +70%",
            "ja": "【R】承認上限チェック +70%",
            "vi": "【R】Kiểm tra hạn mức cấp quyền +70%",
        },
        "buff": {
            "zh-TW": "增益：+30 Coins",
            "en": "Buff: +30 Coins",
            "ja": "効果：+30 Coins",
            "vi": "Hiệu ứng: +30 Coins",
        },
        "desc": {
            "zh-TW": "簽署交易或代幣授權前看清楚額度，避免隨便開啟無限授權！",
            "en": "Check token approval limits carefully before signing!",
            "ja": "署名や承認の前に利用上限を確認し、安易な無制限許可を避けましょう！",
            "vi": "Kiểm tra kỹ hạn mức trước khi ký duyệt token và tránh cấp quyền không giới hạn tùy tiện!",
        },
    },
]


def get_card_field(card: dict, field: str, lang: str) -> str:
    val = card.get(field, "")
    if isinstance(val, dict):
        return val.get(lang) or val.get("zh-TW") or next(iter(val.values()), "")
    return str(val)


# ==========================================
# 🎬 10 關多語系短影音教材＋隨堂測驗題庫
# ==========================================
UNITS_DATA = [
    {
        "key": "unit_1",
        "short_label": {"zh-TW": "第1關", "en": "Stg 1", "ja": "第1問", "vi": "Chặng 1"},
        "badge_icon": "🚨",
        "accent_hex": "#f43f5e",
        "grad_css": "linear-gradient(135deg, #1e1b4b 0%, #881337 100%)",
        "title": {
            "zh-TW": "保證獲利、穩賺不賠群組",
            "en": "Guaranteed Profit & Sure-Win Groups",
            "ja": "「絶対儲かる・元本保証」投資グループ",
            "vi": "Nhóm đầu tư cam kết lợi nhuận & chắc thắng",
        },
        "concept": {
            "zh-TW": "凡是群組或老師喊出「保證獲利、穩賺不賠、內線飆股」，100% 是詐騙話術，先出金小甜頭再誘騙大筆加碼。",
            "en": "Any group or 'mentor' promising guaranteed profits, zero risk, or insider tips is a red flag—often giving small early payouts before luring bigger deposits.",
            "ja": "「必ず儲かる」「リスクなし」「インサイダー情報」をうたうグループや講師は危険です。最初は少額を出金させて信用させ、大金を入金させる手口に注意しましょう。",
            "vi": "Mọi nhóm hay 'chuyên gia' hứa lợi nhuận chắc chắn, không rủi ro hoặc phím hàng nội bộ đều là dấu hiệu cảnh báo cao.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・進群話術", "群組或老師狂喊「保證獲利、穩賺不賠、內線帶單」", "📈 甜言蜜語吸睛"),
                ("STEP 2・先給小甜頭", "前期先讓你領到一點小錢，讓你誤以為真的能穩賺", "🍬 降低你的戒心"),
                ("STEP 3・加碼被卡關", "投入大筆資金想出金時，卻出現各種理由卡住或失聯", "🔒 本金拿不回來"),
                ("防詐口訣", "穩賺不賠＝100% 詐騙！直接退出＋封鎖＋165 查證", "🛡️ 守住辛苦錢"),
            ],
            "en": [
                ("STEP 1 · Lure", "Chat groups hype 'guaranteed returns' and 'VIP signals'", "📈 Too good to be true"),
                ("STEP 2 · Small Bait", "Early small withdrawals make the platform look legitimate", "🍬 Lowers your guard"),
                ("STEP 3 · Withdrawal Block", "Big deposits get stuck behind 'taxes' or 'fees'—or chat vanishes", "🔒 Funds locked"),
                ("Golden Rule", "Guaranteed profit = High scam risk. Exit, block & verify!", "🛡️ Protect your funds"),
            ],
            "ja": [
                ("STEP 1・勧誘", "グループや講師が「確実に儲かる」「特別情報」と煽る", "📈 うますぎる話に注意"),
                ("STEP 2・少額出金", "最初は少額が出金でき、本物だと信じ込ませる", "🍬 警戒心を解く"),
                ("STEP 3・出金停止", "大きな資金を入れると手数料や審査を理由に出金できなくなる", "🔒 資金が戻らない"),
                ("合言葉", "「絶対儲かる」は危険信号！すぐ退出・ブロック・相談", "🛡️ 資産を守る"),
            ],
            "vi": [
                ("STEP 1・Dụ dỗ", "Nhóm chat tung hô 'lợi nhuận đảm bảo' và 'tín hiệu VIP'", "📈 Quá dễ tin bất thường"),
                ("STEP 2・Mồi nhử nhỏ", "Cho rút số tiền nhỏ ban đầu để tạo lòng tin", "🍬 Làm bạn mất cảnh giác"),
                ("STEP 3・Chặn rút tiền", "Nạp lớn rồi muốn rút thì bị kẹt phí/thuế hoặc mất liên lạc", "🔒 Kẹt vốn"),
                ("Khẩu quyết", "Cam kết lãi chắc chắn = Nguy cơ lừa đảo cao. Rời nhóm & kiểm chứng!", "🛡️ Bảo vệ tiền của bạn"),
            ],
        },
        "praise": {
            "zh-TW": "你對『穩賺不賠、保證獲利』群組零妥協，防詐雷達滿格！",
            "en": "Zero tolerance for 'guaranteed profit' hype—your scam radar is locked in!",
            "ja": "「絶対儲かる」の誘いに乗らない判断力、さすがです！",
            "vi": "Tỉnh táo trước lời mời 'lãi chắc chắn'—radar cảnh giác của bạn rất chuẩn!",
        },
        "q_title": {
            "zh-TW": "隨堂考：遇到社群群組宣稱「保證獲利、穩賺不賠、帶單操作」，最安全的做法是？",
            "en": "Quiz: When a chat group promises 'guaranteed profits, zero risk, and signal trading', what is safest?",
            "ja": "クイズ：SNSグループで「絶対儲かる・元本保証・指示通り取引」と言われたらどうするのが安全？",
            "vi": "Câu hỏi: Khi nhóm chat hứa 'lợi nhuận đảm bảo, không rủi ro, đánh theo lệnh', cách an toàn nhất là gì?",
        },
        "options": {
            "zh-TW": ["先投入小額資金試試水溫", "100% 高度疑似詐騙，立即退出並封鎖檢舉", "把資金轉給老師代操比較省事"],
            "en": ["Deposit a small amount first to test it", "Treat as high-risk scam—leave, block & report immediately", "Transfer funds to the 'mentor' to manage for you"],
            "ja": ["まずは少額だけ入金して試す", "詐欺の疑いが非常に高いため、すぐ退出してブロック・通報する", "面倒なので講師に資金運用を任せる"],
            "vi": ["Nạp thử một ít tiền trước", "Cảnh giác cao độ nguy cơ lừa đảo—rời nhóm, chặn và báo cáo ngay", "Chuyển tiền cho 'thầy' đánh hộ cho nhanh"],
        },
        "correct": {
            "zh-TW": "100% 高度疑似詐騙，立即退出並封鎖檢舉",
            "en": "Treat as high-risk scam—leave, block & report immediately",
            "ja": "詐欺の疑いが非常に高いため、すぐ退出してブロック・通報する",
            "vi": "Cảnh giác cao độ nguy cơ lừa đảo—rời nhóm, chặn và báo cáo ngay",
        },
    },
    {
        "key": "unit_2",
        "short_label": {"zh-TW": "第2關", "en": "Stg 2", "ja": "第2問", "vi": "Chặng 2"},
        "badge_icon": "🔐",
        "accent_hex": "#6366f1",
        "grad_css": "linear-gradient(135deg, #0f172a 0%, #3730a3 100%)",
        "title": {
            "zh-TW": "助記詞絕對不上雲端",
            "en": "Never Store Seed Phrases in the Cloud",
            "ja": "シードフレーズはクラウドに保存しない",
            "vi": "Tuyệt đối không lưu seed phrase lên đám mây",
        },
        "concept": {
            "zh-TW": "12 或 24 個英文助記詞就是錢包最高權限。千萬不要拍照存相簿、貼到 LINE 記事本或丟上雲端硬碟。",
            "en": "Your 12- or 24-word seed phrase equals full wallet control. Never save photos in cloud albums, chat notes, or cloud drives.",
            "ja": "12語や24語のシードフレーズはウォレットの鍵そのもの。写真やメモアプリ、クラウドストレージに保存しないでください。",
            "vi": "12 hoặc 24 từ khóa khôi phục nắm quyền kiểm soát ví. Không chụp ảnh lưu album, ghi chú chat hay ổ đĩa đám mây.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・什麼是助記詞", "12 或 24 個單字＝錢包金庫的唯一萬能鑰匙", "🔑 誰拿到就能轉走資產"),
                ("STEP 2・雲端風險", "拍照存相簿、放 LINE 記事本或雲端硬碟，一旦帳號外洩就完蛋", "☁️ 雲端不是保險箱"),
                ("STEP 3・正確保存", "用筆抄寫在紙本或金屬板上，放在安全隱密處", "📝 離線保存最安心"),
                ("防詐口訣", "助記詞不上雲端，任何自稱客服或朋友要都不給！", "🛡️ 金庫不外流"),
            ],
            "en": [
                ("STEP 1 · Master Key", "12 or 24 words = full access to every fund in the wallet", "🔑 Anyone with them can drain it"),
                ("STEP 2 · Cloud Leak Risk", "Screenshots in cloud photo roll or chat notes can be exposed", "☁️ Cloud is not cold storage"),
                ("STEP 3 · Offline Backup", "Write them down on paper or metal backup kept offline & safe", "📝 Physical & private"),
                ("Golden Rule", "Never put seed phrases in the cloud or share with anyone!", "🛡️ Vault stays safe"),
            ],
            "ja": [
                ("STEP 1・重要度", "12語・24語のフレーズ＝資産を動かせるマスターキー", "🔑 知られると資産を失う"),
                ("STEP 2・クラウドの危険", "スクショやチャットメモ、クラウド保存は漏洩リスクがある", "☁️ クラウドは万能ではない"),
                ("STEP 3・オフライン保管", "紙や金属プレートなどに手書きし、安全な場所で保管する", "📝 オフライン管理が基本"),
                ("合言葉", "クラウド保存NG！サポートや知人にも絶対に教えない", "🛡️ 鍵を徹底ガード"),
            ],
            "vi": [
                ("STEP 1・Chìa khóa vạn năng", "12 hoặc 24 từ = quyền truy cập toàn bộ tài sản trong ví", "🔑 Có từ khóa là mất tài sản"),
                ("STEP 2・Rủi ro đám mây", "Ảnh chụp màn hình hoặc ghi chú chat có nguy cơ rò rỉ", "☁️ Đám mây không phải két sắt"),
                ("STEP 3・Lưu ngoại tuyến", "Ghi chép ra giấy hoặc bản kim loại và cất giữ an toàn", "📝 Lưu trữ ngoại tuyến"),
                ("Khẩu quyết", "Không đưa lên đám mây và không tiết lộ cho bất kỳ ai!", "🛡️ Giữ chặt két ví"),
            ],
        },
        "praise": {
            "zh-TW": "助記詞不上雲端是最高鐵律，你的錢包金庫安全穩固！",
            "en": "Keeping seed phrases off the cloud is top-tier wallet discipline!",
            "ja": "シードフレーズをクラウドに置かない鉄則、しっかり守れています！",
            "vi": "Không đưa seed phrase lên đám mây là nguyên tắc vàng—ví của bạn an toàn hơn hẳn!",
        },
        "q_title": {
            "zh-TW": "隨堂考：下列哪一種保存助記詞的方式最危險、最容易被盜走資產？",
            "en": "Quiz: Which way of storing a seed phrase is the riskiest?",
            "ja": "クイズ：シードフレーズの保管方法として最も危険なのはどれ？",
            "vi": "Câu hỏi: Cách lưu trữ seed phrase nào rủi ro cao nhất?",
        },
        "options": {
            "zh-TW": ["手抄在紙本並放在安全隱密處", "截圖存在手機雲端相簿或 LINE 記事本", "使用離線硬體錢包搭配紙本備份"],
            "en": ["Handwrite on paper and store in a secure private place", "Save a screenshot in a synced cloud photo album or chat note", "Use a hardware wallet with an offline physical backup"],
            "ja": ["紙に手書きして安全な場所に保管する", "スクショをクラウド写真やチャットメモに保存する", "ハードウェアウォレットとオフライン控えを併用する"],
            "vi": ["Ghi tay ra giấy và cất ở nơi kín đáo an toàn", "Chụp ảnh màn hình lưu vào album đồng bộ đám mây hoặc ghi chú chat", "Dùng ví cứng ngoại tuyến kết hợp bản lưu giấy"],
        },
        "correct": {
            "zh-TW": "截圖存在手機雲端相簿或 LINE 記事本",
            "en": "Save a screenshot in a synced cloud photo album or chat note",
            "ja": "スクショをクラウド写真やチャットメモに保存する",
            "vi": "Chụp ảnh màn hình lưu vào album đồng bộ đám mây hoặc ghi chú chat",
        },
    },
    {
        "key": "unit_3",
        "short_label": {"zh-TW": "第3關", "en": "Stg 3", "ja": "第3問", "vi": "Chặng 3"},
        "badge_icon": "🎁",
        "accent_hex": "#10b981",
        "grad_css": "linear-gradient(135deg, #0f172a 0%, #065f46 100%)",
        "title": {
            "zh-TW": "Discord / TG 假官方空投",
            "en": "Fake Official Airdrops on Discord & Telegram",
            "ja": "Discord・Telegram の偽公式エアドロップ",
            "vi": "Airdrop mạo danh chính thức trên Discord / Telegram",
        },
        "concept": {
            "zh-TW": "突然收到自稱官方人員或管理員私訊「中大獎／免費空投」，點進去連錢包往往就是惡意釣魚網站。",
            "en": "Unsolicited DMs claiming 'free airdrop' or 'whitelist win' often lead to drainer sites that steal tokens upon signing.",
            "ja": "「無料エアドロップ当選」などの突然のDMは、接続や署名で資産を奪うフィッシングサイトへ誘導することがあります。",
            "vi": "Tin nhắn riêng bất ngờ báo 'trúng airdrop miễn phí' thường dẫn tới trang giả mạo rút cạn token khi ký duyệt.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・突發好康私訊", "陌生管理員私訊：「恭喜你抽中免費空投／白名單！」", "🎁 天上掉下來的禮物"),
                ("STEP 2・假官網連結", "附帶看似像官方的網址，催促你趕快連接錢包領取", "🎣 釣魚網站等上鉤"),
                ("STEP 3・資產被清空", "一按下連接或簽名，錢包裡的代幣可能立刻被轉走", "💸 領空投變丟代幣"),
                ("防詐口訣", "陌生私訊送空投先懷疑，回官方公告查證再說！", "🛡️ 不盲點不明連結"),
            ],
            "en": [
                ("STEP 1 · Surprise DM", "A 'mod' DMs you: 'Congrats! Claim your free airdrop now!'", "🎁 Unsolicited reward"),
                ("STEP 2 · Phishing Link", "Points to a lookalike page urging fast wallet connection", "🎣 Drainer trap"),
                ("STEP 3 · Wallet Drained", "Signing a malicious prompt can transfer assets out fast", "💸 Airdrop turns into loss"),
                ("Golden Rule", "Verify via official announcements—never trust random DMs!", "🛡️ Stay skeptical"),
            ],
            "ja": [
                ("STEP 1・突然のDM", "運営を名乗るDMで「エアドロップ当選！今すぐ受取」と届く", "🎁 うまい話に注意"),
                ("STEP 2・偽サイト誘導", "公式サイト風のURLからウォレット接続を急かす", "🎣 フィッシングの罠"),
                ("STEP 3・資産流出", "署名や承認を行うとトークンが抜き取られる恐れがある", "💸 受け取るつもりが被害に"),
                ("合言葉", "DMのURLはすぐ開かず、公式発表で事実確認しよう", "🛡️ 冷静に確認"),
            ],
            "vi": [
                ("STEP 1・Tin nhắn bất ngờ", "'Mod' nhắn riêng: 'Chúc mừng bạn trúng airdrop miễn phí!'", "🎁 Quà từ trên trời rơi xuống"),
                ("STEP 2・Liên kết giả mạo", "Dẫn tới trang giống web thật và giục nối ví nhận thưởng", "🎣 Bẫy lừa đảo"),
                ("STEP 3・Mất tài sản", "Ký lệnh độc hại có thể khiến tài sản bị rút đi nhanh chóng", "💸 Nhận quà hóa mất coin"),
                ("Khẩu quyết", "Tin nhắn lạ báo airdrop hãy nghi ngờ và kiểm tra kênh chính thức!", "🛡️ Không bấm bừa link lạ"),
            ],
        },
        "praise": {
            "zh-TW": "面對假空投誘惑不心動、不盲點，釣魚駭客拿你沒轍！",
            "en": "Calm and skeptical against fake airdrop DMs—drainers won't catch you!",
            "ja": "偽エアドロップのDMに惑わされない冷静さ、素晴らしいです！",
            "vi": "Giữ vững sự tỉnh táo trước bẫy airdrop giả—kẻ lừa đảo khó qua mặt bạn!",
        },
        "q_title": {
            "zh-TW": "隨堂考：在 Discord 收到陌生管理員私訊通知領取免費空投並附連結，您應該？",
            "en": "Quiz: You get a DM on Discord from a 'mod' with a link to claim a free airdrop. What should you do?",
            "ja": "クイズ：Discord で運営を名乗る人から無料エアドロップのURL付きDMが来たらどうする？",
            "vi": "Câu hỏi: Nhận tin nhắn riêng trên Discord từ người tự xưng 'mod' kèm link nhận airdrop miễn phí, bạn nên làm gì?",
        },
        "options": {
            "zh-TW": ["立刻點擊連結並連接主力錢包領取", "不要點擊陌生私訊連結，改至官方公告管道查證", "把錢包密碼輸入網頁驗證資格"],
            "en": ["Click immediately and connect your main wallet", "Ignore the DM link and verify through official channels first", "Enter your wallet password on the page to verify"],
            "ja": ["すぐURLを開いてメインウォレットを接続する", "DMのURLは開かず、公式告知チャンネルで確認する", "資格確認のためページにパスワードを入力する"],
            "vi": ["Bấm ngay và nối ví chính để nhận", "Không bấm link tin nhắn lạ, kiểm tra qua kênh thông báo chính thức trước", "Nhập mật khẩu ví vào trang để xác minh"],
        },
        "correct": {
            "zh-TW": "不要點擊陌生私訊連結，改至官方公告管道查證",
            "en": "Ignore the DM link and verify through official channels first",
            "ja": "DMのURLは開かず、公式告知チャンネルで確認する",
            "vi": "Không bấm link tin nhắn lạ, kiểm tra qua kênh thông báo chính thức trước",
        },
    },
    {
        "key": "unit_4",
        "short_label": {"zh-TW": "第4關", "en": "Stg 4", "ja": "第4問", "vi": "Chặng 4"},
        "badge_icon": "✍️",
        "accent_hex": "#f59e0b",
        "grad_css": "linear-gradient(135deg, #1e1b4b 0%, #92400e 100%)",
        "title": {
            "zh-TW": "Permit2 無限授權陷阱",
            "en": "Unlimited Approval & Permit2 Traps",
            "ja": "無制限の承認・Permit2 の落とし穴",
            "vi": "Bẫy cấp quyền không giới hạn & Permit2",
        },
        "concept": {
            "zh-TW": "簽署授權（Approval / Permit）時若按下「無限額度」，未來即使離開該網站，惡意合約仍可能把代幣搬空。",
            "en": "Granting unlimited token approval lets a malicious or compromised contract spend tokens later even after you leave the site.",
            "ja": "トークン承認（Approval/Permit）で「無制限」を許可すると、サイトを離れた後でも悪意あるコントラクトに動かされるリスクがあります。",
            "vi": "Cấp quyền token không giới hạn khiến hợp đồng độc hại hoặc bị xâm nhập có thể rút token kể cả sau khi bạn rời trang.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・跳出授權視窗", "網頁要求你簽署代幣授權額度，預設常跳出大額或無限", "📄 看清楚再按確認"),
                ("STEP 2・無限授權風險", "選「無限授權」就像把提款卡交給對方且不設上限", "⚠️ 潛在風險高"),
                ("STEP 3・控管與撤銷", "只授權剛好需要的額度，不用的授權記得定期撤銷", "🧹 定期清理權限"),
                ("防詐口訣", "簽名之前看額度，不隨便開無限授權！", "🛡️ 權限精準控管"),
            ],
            "en": [
                ("STEP 1 · Approval Prompt", "A dApp asks you to approve token spending limits", "📄 Read before signing"),
                ("STEP 2 · Unlimited Risk", "Unlimited approval leaves a wide spending allowance open", "⚠️ Higher exposure"),
                ("STEP 3 · Cap & Revoke", "Approve only what you need and revoke unused allowances", "🧹 Audit permissions"),
                ("Golden Rule", "Check allowance amounts and avoid casual unlimited approvals!", "🛡️ Least privilege"),
            ],
            "ja": [
                ("STEP 1・承認画面", "トークンの利用上限（Allowance）の署名画面が表示される", "📄 内容をよく確認"),
                ("STEP 2・無制限のリスク", "無制限のまま承認すると、上限なしで引き出せる状態になり得る", "⚠️ リスクが高い"),
                ("STEP 3・制限と解除", "必要な分だけ承認し、不要な権限は定期的に解除する", "🧹 権限を見直す"),
                ("合言葉", "署名前に上限チェック！安易な無制限承認は避けよう", "🛡️ 最小権限の原則"),
            ],
            "vi": [
                ("STEP 1・Cửa sổ cấp quyền", "dApp yêu cầu ký duyệt hạn mức sử dụng token", "📄 Đọc kỹ trước khi ký"),
                ("STEP 2・Rủi ro không giới hạn", "Cấp quyền không giới hạn mở ra mức chi tiêu lớn", "⚠️ Rủi ro cao hơn"),
                ("STEP 3・Giới hạn & Thu hồi", "Chỉ duyệt đủ mức cần thiết và thu hồi quyền không dùng", "🧹 Rà soát quyền định kỳ"),
                ("Khẩu quyết", "Xem hạn mức trước khi ký, không bật cấp quyền vô hạn bừa bãi!", "🛡️ Kiểm soát quyền chặt chẽ"),
            ],
        },
        "praise": {
            "zh-TW": "懂得控管授權額度就是資安高手的日常，資產安全再加分！",
            "en": "Managing approval allowances is a hallmark of smart Web3 security!",
            "ja": "承認額を意識して管理できるのは高いセキュリティ意識の証拠です！",
            "vi": "Biết kiểm soát hạn mức cấp quyền là thói quen bảo mật rất tốt!",
        },
        "q_title": {
            "zh-TW": "隨堂考：簽署錢包代幣授權時，遇到「無限授權」請求，較安全的做法是？",
            "en": "Quiz: When prompted for 'unlimited' token approval in a wallet, what is safer?",
            "ja": "クイズ：ウォレットで「無制限の承認」を求められたとき、より安全な対応は？",
            "vi": "Câu hỏi: Khi ví yêu cầu cấp quyền token 'không giới hạn', cách an toàn hơn là gì?",
        },
        "options": {
            "zh-TW": ["全部直接按確認，省得每次都要簽名", "確認合約可信度，僅授權所需額度，不用時可撤銷", "把助記詞貼到授權視窗確認"],
            "en": ["Click confirm on everything to avoid signing again", "Verify contract trust, approve only needed amounts & revoke when unused", "Paste your seed phrase into the prompt to verify"],
            "ja": ["手間を省くためすべて無条件で承認する", "信頼性を確認し、必要な分だけ承認して不要になったら解除する", "確認のためにシードフレーズを入力する"],
            "vi": ["Bấm xác nhận tất cả cho đỡ tốn công ký lại", "Kiểm tra độ tin cậy, chỉ duyệt mức cần dùng và thu hồi khi không dùng", "Dán seed phrase vào cửa sổ để xác nhận"],
        },
        "correct": {
            "zh-TW": "確認合約可信度，僅授權所需額度，不用時可撤銷",
            "en": "Verify contract trust, approve only needed amounts & revoke when unused",
            "ja": "信頼性を確認し、必要な分だけ承認して不要になったら解除する",
            "vi": "Kiểm tra độ tin cậy, chỉ duyệt mức cần dùng và thu hồi khi không dùng",
        },
    },
    {
        "key": "unit_5",
        "short_label": {"zh-TW": "第5關", "en": "Stg 5", "ja": "第5問", "vi": "Chặng 5"},
        "badge_icon": "🕵️",
        "accent_hex": "#8b5cf6",
        "grad_css": "linear-gradient(135deg, #0f172a 0%, #5b21b6 100%)",
        "title": {
            "zh-TW": "仿冒網域與相似拼字",
            "en": "Lookalike Domains & Typosquatting",
            "ja": "なりすましドメインと類似スペル",
            "vi": "Tên miền giả mạo & Chính tả dễ nhầm",
        },
        "concept": {
            "zh-TW": "釣魚網站常把字母替換成相似字元（例如少一劃、多一槓或 Punycode），外觀超像但網域完全不同。",
            "en": "Phishing sites often tweak letters, add hyphens, or use lookalike characters/Punycode to imitate trusted brands.",
            "ja": "フィッシングサイトはスペルのわずかな違いや類似文字・Punycode を使い、本物そっくりに見せかけます。",
            "vi": "Trang lừa đảo thường sửa vài chữ, thêm dấu gạch ngang hoặc dùng ký tự giống nhau để giả mạo thương hiệu.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・長得超像的網址", "搜尋廣告或假客服丟來連結，乍看跟官網幾乎一模一樣", "👀 拼字只差一點點"),
                ("STEP 2・檢查主網域", "仔細看網址列主網域：多字、少字或奇怪的網域後綴", "🔍 對照官方正確網址"),
                ("STEP 3・書籤最安全", "要登入或操作資產時，用自己平常存好的書籤進入", "⭐ 不點來路不明廣告"),
                ("防詐口訣", "看準主網域再登入，相似拼字多一分警覺！", "🛡️ 識破假官網"),
            ],
            "en": [
                ("STEP 1 · Lookalike URL", "An ad or link looks almost identical to the official site", "👀 Subtle spelling trick"),
                ("STEP 2 · Check Root Domain", "Inspect extra words, missing letters, or unusual TLDs", "🔍 Compare with real URL"),
                ("STEP 3 · Use Bookmarks", "Open sensitive sites from trusted bookmarks, not ads", "⭐ Safer habit"),
                ("Golden Rule", "Verify the exact domain before logging in or signing!", "🛡️ Spot spoofing"),
            ],
            "ja": [
                ("STEP 1・そっくりなURL", "広告やリンクが公式サイトとよく似た見た目をしている", "👀 1文字違いなどの罠"),
                ("STEP 2・ドメイン確認", "余分な単語や綴りの違い、不自然なTLDを確認する", "🔍 正規URLと照合"),
                ("STEP 3・ブックマーク活用", "重要なサイトは検索広告ではなくブックマークから開く", "⭐ 安全な習慣"),
                ("合言葉", "ログインや操作の前にドメインを必ず確認しよう", "🛡️ 偽サイトを見抜く"),
            ],
            "vi": [
                ("STEP 1・URL giống hệt", "Quảng cáo hoặc link nhìn gần giống trang chính thức", "👀 Mẹo sai khác nhỏ"),
                ("STEP 2・Kiểm tra tên miền", "Xem kỹ chữ thừa, thiếu chữ hoặc đuôi tên miền lạ", "🔍 Đối chiếu tên miền thật"),
                ("STEP 3・Dùng dấu trang", "Mở trang quan trọng từ dấu trang đã lưu thay vì quảng cáo", "⭐ Thói quen an toàn"),
                ("Khẩu quyết", "Xác nhận đúng tên miền trước khi đăng nhập hay ký duyệt!", "🛡️ Nhận diện web giả"),
            ],
        },
        "praise": {
            "zh-TW": "火眼金睛識破假網域，釣魚網站根本騙不到你！",
            "en": "Sharp domain inspection keeps lookalike phishing traps away!",
            "ja": "URLやドメインをしっかり見る習慣、とても頼もしいです！",
            "vi": "Kiểm tra tên miền kỹ càng giúp tránh xa các bẫy giả mạo!",
        },
        "q_title": {
            "zh-TW": "隨堂考：準備登入交易所或錢包網頁前，最應該先檢查哪裡？",
            "en": "Quiz: Before logging into an exchange or wallet site, what should you check first?",
            "ja": "クイズ：取引所やウォレットのページにログインする前、最初に確認すべき点は？",
            "vi": "Câu hỏi: Trước khi đăng nhập sàn hoặc ví web, bạn nên kiểm tra gì đầu tiên?",
        },
        "options": {
            "zh-TW": ["只看網頁背景顏色夠不夠像官方", "仔細核對網址列的「主網域」是否正確無誤", "只要有客服線上聊聊天就代表是真的"],
            "en": ["Only check if the colors look like the brand", "Carefully verify the root domain in the address bar", "Assume a chat widget means the site is genuine"],
            "ja": ["色合いが公式っぽいかだけで判断する", "アドレスバーのドメインが正規のものか正確に確認する", "チャット窓口があるだけで本物だと判断する"],
            "vi": ["Chỉ xem màu nền có giống thương hiệu không", "Kiểm tra kỹ tên miền chính trên thanh địa chỉ", "Thấy có khung chat hỗ trợ là cho rằng trang thật"],
        },
        "correct": {
            "zh-TW": "仔細核對網址列的「主網域」是否正確無誤",
            "en": "Carefully verify the root domain in the address bar",
            "ja": "アドレスバーのドメインが正規のものか正確に確認する",
            "vi": "Kiểm tra kỹ tên miền chính trên thanh địa chỉ",
        },
    },
    {
        "key": "unit_6",
        "short_label": {"zh-TW": "第6關", "en": "Stg 6", "ja": "第6問", "vi": "Chặng 6"},
        "badge_icon": "📞",
        "accent_hex": "#ec4899",
        "grad_css": "linear-gradient(135deg, #1e1b4b 0%, #9d174d 100%)",
        "title": {
            "zh-TW": "假客服與解除分期／凍結",
            "en": "Fake Support & 'Account Freeze' Transfer Scams",
            "ja": "偽サポートと「口座凍結・解除送金」詐欺",
            "vi": "Hỗ trợ giả mạo & Lừa chuyển tiền 'mở khóa tài khoản'",
        },
        "concept": {
            "zh-TW": "無論是網購假客服還是假交易所客服，只要說「帳戶異常、需轉帳驗證或繳保證金才能解鎖」，就是詐騙。",
            "en": "Claims of 'account freeze' or 'verification deposit' demanding transfers or codes are classic social engineering scams.",
            "ja": "「口座が凍結された」「解除のために送金や認証コードが必要」と迫る連絡は詐欺の典型パターンです。",
            "vi": "Tuyên bố 'tài khoản bị khóa' và yêu cầu chuyển tiền hoặc phí xác minh để mở khóa là chiêu dẫn dụ phổ biến.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・製造緊張氣氛", "自稱客服通知：「帳戶異常、違規凍結或誤設分期！」", "⏰ 催你趕快處理"),
                ("STEP 2・要求轉帳驗證", "指示你去 ATM、網銀轉帳或匯款才能解除限制", "🚫 合法平台不會要你轉錢解鎖"),
                ("STEP 3・獨立查證", "掛斷或離開該對話，自己找官方網站公布的客服查證", "📞 走官方管道確認"),
                ("防詐口訣", "只要叫你轉帳匯款來「解鎖／驗證」，就是詐騙！", "🛡️ 遇轉帳先喊停"),
            ],
            "en": [
                ("STEP 1 · Fake Urgency", "'Support' warns your account is frozen or flagged", "⏰ Rushing you to act"),
                ("STEP 2 · Transfer Demand", "Asks you to send funds or 'verification fees' to unlock", "🚫 Red flag request"),
                ("STEP 3 · Independent Check", "Disconnect and look up official support channels yourself", "📞 Verify independently"),
                ("Golden Rule", "Demanding transfers to 'unlock' an account = scam warning!", "🛡️ Pause before paying"),
            ],
            "ja": [
                ("STEP 1・焦らせる手口", "「アカウントが凍結・制限された」と急がせる", "⏰ 冷静さを奪う"),
                ("STEP 2・送金やコード要求", "解除のためとして送金や認証情報の入力を求める", "🚫 危険な要求"),
                ("STEP 3・公式窓口で確認", "一度やり取りを切り、公式サイトの案内から確認する", "📞 自分で確認する"),
                ("合言葉", "「解除のために送金」はまず疑おう！", "🛡️ 落ち着いて確認"),
            ],
            "vi": [
                ("STEP 1・Tạo áp lực gấp", "Tự xưng hỗ trợ báo 'tài khoản bị khóa hoặc lỗi'", "⏰ Thúc giục xử lý gấp"),
                ("STEP 2・Yêu cầu chuyển tiền", "Bảo chuyển khoản hoặc nộp phí mới mở khóa được", "🚫 Dấu hiệu cảnh báo đỏ"),
                ("STEP 3・Tự kiểm chứng", "Ngắt liên lạc và tự tìm kênh hỗ trợ trên trang chính thức", "📞 Kiểm tra độc lập"),
                ("Khẩu quyết", "Yêu cầu chuyển tiền để 'mở khóa' cần dừng lại kiểm tra ngay!", "🛡️ Khoan vội chuyển tiền"),
            ],
        },
        "praise": {
            "zh-TW": "遇到假客服要求轉帳直接識破，守住荷包超冷靜！",
            "en": "Spotting urgency-driven transfer demands keeps your wallet safe!",
            "ja": "焦らせる連絡にも落ち着いて対応できるのは大きな強みです！",
            "vi": "Giữ bình tĩnh trước yêu cầu chuyển tiền gấp giúp bảo vệ tài sản của bạn!",
        },
        "q_title": {
            "zh-TW": "隨堂考：有人自稱平台客服，說您的帳戶被凍結，必須先轉帳一筆資金才能解鎖，您應該？",
            "en": "Quiz: Someone claiming to be support says your account is frozen and requires a transfer to unlock. You should:",
            "ja": "クイズ：サポートを名乗る相手から「凍結解除のため送金が必要」と言われたらどうする？",
            "vi": "Câu hỏi: Người tự xưng hỗ trợ báo tài khoản bị khóa và bắt chuyển tiền để mở, bạn nên làm gì?",
        },
        "options": {
            "zh-TW": ["趕快轉帳過去以免帳戶真的被鎖", "立即停止匯款，透過官方網站公布的管道獨立查證", "把帳號密碼和驗證碼一起交給對方"],
            "en": ["Transfer right away out of panic", "Stop any transfer and verify via official channels independently", "Share passwords and one-time codes with them"],
            "ja": ["焦ってすぐ送金する", "送金を止め、公式サイトの案内から独自に確認する", "パスワードや認証コードを伝える"],
            "vi": ["Chuyển tiền ngay vì sợ khóa tài khoản", "Dừng chuyển tiền và tự kiểm chứng qua kênh chính thức", "Đưa mật khẩu và mã xác thực cho họ"],
        },
        "correct": {
            "zh-TW": "立即停止匯款，透過官方網站公布的管道獨立查證",
            "en": "Stop any transfer and verify via official channels independently",
            "ja": "送金を止め、公式サイトの案内から独自に確認する",
            "vi": "Dừng chuyển tiền và tự kiểm chứng qua kênh chính thức",
        },
    },
    {
        "key": "unit_7",
        "short_label": {"zh-TW": "第7關", "en": "Stg 7", "ja": "第7問", "vi": "Chặng 7"},
        "badge_icon": "📉",
        "accent_hex": "#14b8a6",
        "grad_css": "linear-gradient(135deg, #0f172a 0%, #115e59 100%)",
        "title": {
            "zh-TW": "高息質押與龐氏騙局話術",
            "en": "Unsustainable High Yields & Ponzi Patterns",
            "ja": "異常な高利回り・ポンジスキームの手口",
            "vi": "Lợi nhuận bất thường & Mô hình kiểu Ponzi",
        },
        "concept": {
            "zh-TW": "宣稱「躺賺年化超高利息、穩領分紅、拉人頭加碼」的投資方案，往往是用後面人的本金付前面人的利息。",
            "en": "Schemes promising risk-free sky-high yields or referral bonuses often rely on new deposits to pay earlier ones.",
            "ja": "「ノーリスクで超高利回り」「紹介ボーナスで稼げる」といった話は、新規資金の自転車操業になっている恐れがあります。",
            "vi": "Mô hình hứa lãi suất cao ngất ngưởng không rủi ro hoặc thưởng giới thiệu lớn thường tiềm ẩn rủi ro dòng tiền thiếu bền vững.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・超高報酬誘惑", "宣稱「零風險躺賺超高利息、每天穩領分紅」", "💰 報酬高得不合常理"),
                ("STEP 2・鼓勵拉人頭", "主打推薦朋友加入、拉下線就能拿額外獎金", "👥 靠新資金撐場面"),
                ("STEP 3・資金斷鏈風險", "一旦沒有新資金進來，出金就會延遲甚至停止", "📉 隨時可能無法出金"),
                ("防詐口訣", "超高息又拉人頭要小心，本金安全永遠第一！", "🛡️ 不貪不盲跟"),
            ],
            "en": [
                ("STEP 1 · Extreme Yield Pitch", "Advertises effortless, risk-free super-high daily or annual returns", "💰 Unrealistic promise"),
                ("STEP 2 · Referral Push", "Heavily rewards recruiting friends into the program", "👥 Relies on new inflows"),
                ("STEP 3 · Liquidity Crunch", "Withdrawals stall or halt when new inflows slow down", "📉 High loss risk"),
                ("Golden Rule", "Question extreme yields & referral loops—protect principal first!", "🛡️ Stay grounded"),
            ],
            "ja": [
                ("STEP 1・異常な高利回り", "「リスクなしで毎日高配当」など非現実的な利回りを強調", "💰 仕組みをよく確認"),
                ("STEP 2・紹介報酬の強調", "友人紹介や新規参加の勧誘で報酬が増える仕組み", "👥 新規資金依存に注意"),
                ("STEP 3・出金トラブル", "資金流入が止まると出金遅延や停止が起きやすい", "📉 資産リスクが高い"),
                ("合言葉", "うますぎる利回りと勧誘スキームには慎重になろう", "🛡️ 元本防衛を優先"),
            ],
            "vi": [
                ("STEP 1・Quảng cáo lãi khủng", "Hứa lợi nhuận ngày/năm cực cao và không rủi ro", "💰 Lời hứa khó tin"),
                ("STEP 2・Đẩy mạnh giới thiệu", "Nhấn mạnh thưởng hoa hồng khi mời thêm người tham gia", "👥 Phụ thuộc dòng tiền mới"),
                ("STEP 3・Nguy cơ kẹt thanh khoản", "Khi người nạp mới giảm, việc rút tiền dễ đình trệ", "📉 Rủi ro mất vốn cao"),
                ("Khẩu quyết", "Thận trọng với lãi quá cao & lôi kéo—ưu tiên giữ gốc!", "🛡️ Tỉnh táo trước lợi nhuận"),
            ],
        },
        "praise": {
            "zh-TW": "看穿超高息與拉人頭話術，不被甜頭沖昏頭！",
            "en": "Seeing through unrealistic yield pitches keeps your principal protected!",
            "ja": "非現実的な利回りの話に惑わされない視点、とても大切です！",
            "vi": "Nhận diện lời hứa lợi nhuận phi thực tế giúp bảo vệ vốn tốt hơn!",
        },
        "q_title": {
            "zh-TW": "隨堂考：某平台宣稱「穩領超高利息且推薦朋友加入可拿高獎金」，最需要警覺什麼風險？",
            "en": "Quiz: A platform promises 'steady super-high yields plus big referral rewards'. What is the key risk?",
            "ja": "クイズ：「安定した超高利回り＋紹介報酬」をうたうサービスで最も警戒すべきリスクは？",
            "vi": "Câu hỏi: Nền tảng hứa 'lãi cực cao ổn định kèm thưởng giới thiệu lớn', rủi ro chính cần cảnh giác là gì?",
        },
        "options": {
            "zh-TW": ["可能是高風險資金盤／龐氏騙局，隨時可能無法出金", "利息越高代表平台越安全可靠", "只要朋友先試過就一定沒問題"],
            "en": ["High-risk Ponzi-like structure with potential withdrawal freezes", "Higher yield always means higher safety", "Safe just because a friend tried it first"],
            "ja": ["ポンジスキーム的な仕組みで突然出金できなくなるリスクがある", "利回りが高いほど安全性が高い", "知人が先に試していれば必ず安全"],
            "vi": ["Cấu trúc kiểu Ponzi rủi ro cao, dễ gặp tình trạng ngừng rút tiền", "Lãi càng cao thì nền tảng càng an toàn", "Cứ có bạn thử trước là chắc chắn ổn"],
        },
        "correct": {
            "zh-TW": "可能是高風險資金盤／龐氏騙局，隨時可能無法出金",
            "en": "High-risk Ponzi-like structure with potential withdrawal freezes",
            "ja": "ポンジスキーム的な仕組みで突然出金できなくなるリスクがある",
            "vi": "Cấu trúc kiểu Ponzi rủi ro cao, dễ gặp tình trạng ngừng rút tiền",
        },
    },
    {
        "key": "unit_8",
        "short_label": {"zh-TW": "第8關", "en": "Stg 8", "ja": "第8問", "vi": "Chặng 8"},
        "badge_icon": "💔",
        "accent_hex": "#f97316",
        "grad_css": "linear-gradient(135deg, #1e1b4b 0%, #9a3412 100%)",
        "title": {
            "zh-TW": "社交工程與假交友投資",
            "en": "Social Engineering & Romance-Investment Scams",
            "ja": "SNS・マッチングアプリからの投資誘導",
            "vi": "Thao túng tâm lý & Lừa đảo kết bạn mời đầu tư",
        },
        "concept": {
            "zh-TW": "網路認識不久就熱烈關心、建立信任，隨後帶你操作特定交易平台或投資標的，是常見的養套殺手法。",
            "en": "Building quick emotional trust online before steering you to an unfamiliar trading platform is a common scam pattern.",
            "ja": "SNSやアプリで急接近して信頼を得た後、見慣れない取引サイトや投資へ誘導する手口に注意が必要です。",
            "vi": "Làm quen và tạo niềm tin nhanh trên mạng rồi rủ đầu tư vào nền tảng lạ là kịch bản thường gặp.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・快速建立感情", "剛認識不久就天天噓寒問暖、建立高度信任感", "💬 讓你卸下防備心"),
                ("STEP 2・引導特定平台", "聊到理財時，帶你到「他熟悉的專屬平台」操作", "📊 帳面數字看似很甜"),
                ("STEP 3・出金處處受阻", "想把獲利或本金領出來時，卻被要求繳費或卡住", "💔 感情與資金雙失"),
                ("防詐口訣", "網聊升溫卻帶你去陌生平台投資，立刻踩煞車！", "🛡️ 交友不碰陌生投資"),
            ],
            "en": [
                ("STEP 1 · Fast Bond", "An online match builds rapid trust and daily attention", "💬 Lowers defenses"),
                ("STEP 2 · Platform Push", "Suggests investing on a 'private platform' they know", "📊 Fake gains shown"),
                ("STEP 3 · Withdrawal Hurdles", "Cashing out hits blocks, extra fees, or ghosting", "💔 Emotional & financial loss"),
                ("Golden Rule", "Brake hard when online chats pivot to unfamiliar trading apps!", "🛡️ Keep boundaries"),
            ],
            "ja": [
                ("STEP 1・急接近と信頼構築", "やり取りを始めてすぐ親密になり、安心させる", "💬 警戒心を解く"),
                ("STEP 2・独自プラットフォーム誘導", "投資の話題になり、特定の取引サイトやアプリを勧める", "📊 画面上の利益を見せる"),
                ("STEP 3・出金できない", "出金しようとすると手数料を請求されたり連絡が取れなくなったりする", "💔 大きな被害につながる"),
                ("合言葉", "親しくなった相手からの見慣れない投資誘導は要注意！", "🛡️ 冷静に線引きする"),
            ],
            "vi": [
                ("STEP 1・Tạo thân thiết nhanh", "Mới quen đã quan tâm sát sao để tạo sự tin tưởng", "💬 Giảm cảnh giác"),
                ("STEP 2・Dẫn sang sàn lạ", "Đổi sang rủ đầu tư trên nền tảng 'riêng' họ giới thiệu", "📊 Số dư lãi trông hấp dẫn"),
                ("STEP 3・Khó rút tiền", "Muốn rút lại vướng phí hoặc bị ngắt liên lạc", "💔 Thiệt hại kép"),
                ("Khẩu quyết", "Trò chuyện thân quen mà dẫn tới sàn lạ thì dừng lại ngay!", "🛡️ Giữ ranh giới rõ ràng"),
            ],
        },
        "praise": {
            "zh-TW": "理智線穩穩在線，交友與投資界線劃分得非常清楚！",
            "en": "Clear boundaries between online socializing and investing keep you safe!",
            "ja": "やり取りの親しさと投資の安全性を分けて考えられるのは立派です！",
            "vi": "Giữ ranh giới rõ ràng giữa kết bạn và đầu tư giúp bạn tránh nhiều rủi ro!",
        },
        "q_title": {
            "zh-TW": "隨堂考：剛在網路認識不久的朋友，熱心教您在特定平台做投資並秀出獲利截圖，您應該？",
            "en": "Quiz: Someone you recently met online eagerly guides you to invest on a specific platform with profit screenshots. You should:",
            "ja": "クイズ：知り合ったばかりの相手から、利益スクショ付きで特定の投資サイトを勧められたらどうする？",
            "vi": "Câu hỏi: Người mới quen trên mạng nhiệt tình hướng dẫn đầu tư sàn lạ kèm ảnh lãi, bạn nên làm gì?",
        },
        "options": {
            "zh-TW": ["聽從對方指示下載指定 App 或連結入金", "保持警覺，切勿輕信網友推薦的陌生交易管道", "把身分證正反面傳給對方幫忙開戶"],
            "en": ["Follow their link/app and deposit funds", "Stay cautious and avoid unfamiliar trading channels pushed online", "Send ID photos so they can open an account for you"],
            "ja": ["言われた通りにアプリやURLから入金する", "警戒心を持ち、見慣れない取引先への入金は控える", "口座開設のため本人確認書類を送る"],
            "vi": ["Tải app hoặc bấm link theo họ và nạp tiền", "Giữ cảnh giác, không tin vội kênh giao dịch lạ do người quen mạng gợi ý", "Gửi ảnh giấy tờ tùy thân để họ mở hộ tài khoản"],
        },
        "correct": {
            "zh-TW": "保持警覺，切勿輕信網友推薦的陌生交易管道",
            "en": "Stay cautious and avoid unfamiliar trading channels pushed online",
            "ja": "警戒心を持ち、見慣れない取引先への入金は控える",
            "vi": "Giữ cảnh giác, không tin vội kênh giao dịch lạ do người quen mạng gợi ý",
        },
    },
    {
        "key": "unit_9",
        "short_label": {"zh-TW": "第9關", "en": "Stg 9", "ja": "第9問", "vi": "Chặng 9"},
        "badge_icon": "🧱",
        "accent_hex": "#3b82f6",
        "grad_css": "linear-gradient(135deg, #0f172a 0%, #1e40af 100%)",
        "title": {
            "zh-TW": "錢包分層管理（熱錢包／冷錢包）",
            "en": "Wallet Tiering: Daily Hot vs. Vault Storage",
            "ja": "ウォレットの階層管理（日常用と保管用）",
            "vi": "Phân tầng ví: Ví dùng hằng ngày & Ví lưu trữ chính",
        },
        "concept": {
            "zh-TW": "日常互動、領測試或玩 DApp 用「小額熱錢包」；主力資產放「冷錢包／安全錢包」，把風險隔離開來。",
            "en": "Use a small-balance wallet for daily dApp experiments and keep core holdings isolated in cold or vault storage.",
            "ja": "日々の操作やテストには少額用ウォレットを使い、主力資産は別の安全な保管用ウォレットに分けるのが効果的です。",
            "vi": "Dùng ví số dư nhỏ cho tương tác/dApp hằng ngày; tách riêng tài sản chính sang ví lưu trữ an toàn.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・日常互動錢包", "平常逛網站、測試互動只放「小額資金」", "⚡ 方便但風險隔離"),
                ("STEP 2・主力安全錢包", "主要資產分開存放，不隨便連接陌生網頁簽名", "🧊 降低單點全軍覆沒風險"),
                ("STEP 3・風險最小化", "就算日常錢包遇到狀況，主力資產也能受到保護", "🧱 分層防護更穩健"),
                ("防詐口訣", "雞蛋不放同一個籃子，日常互動與主力資產要分開！", "🛡️ 分層管理最穩"),
            ],
            "en": [
                ("STEP 1 · Daily Hot Wallet", "Hold only small amounts for dApps and new interactions", "⚡ Convenient & isolated"),
                ("STEP 2 · Core Vault Wallet", "Keep main savings separate and off random site prompts", "🧊 Limits blast radius"),
                ("STEP 3 · Layered Defense", "Core assets stay safer even if a daily wallet faces trouble", "🧱 Strong compartmentalization"),
                ("Golden Rule", "Don't put all eggs in one basket—separate daily & core funds!", "🛡️ Smart isolation"),
            ],
            "ja": [
                ("STEP 1・日常操作用ウォレット", "新しいサイトやテストには少額だけ入れて使う", "⚡ 利便性と分離の両立"),
                ("STEP 2・主力保管用ウォレット", "主要資産は分けて保管し、安易な外部接続をしない", "🧊 被害範囲を抑える"),
                ("STEP 3・多層防御", "日常用でトラブルが起きても主力資産を守りやすい", "🧱 リスク分散"),
                ("合言葉", "卵は一つのカゴに盛らない！日常用と保管用を分けよう", "🛡️ 階層管理で安心"),
            ],
            "vi": [
                ("STEP 1・Ví tương tác hằng ngày", "Chỉ giữ số tiền nhỏ khi thử nghiệm hoặc dùng dApp", "⚡ Tiện lợi & tách biệt"),
                ("STEP 2・Ví lưu trữ chính", "Tách tài sản chính, hạn chế kết nối bừa bãi", "🧊 Giảm phạm vi rủi ro"),
                ("STEP 3・Phòng thủ nhiều lớp", "Ví phụ gặp sự cố vẫn bảo vệ tốt hơn phần tài sản chính", "🧱 Phân tầng an toàn"),
                ("Khẩu quyết", "Không bỏ chung một giỏ—tách ví dùng thường với ví lưu trữ!", "🛡️ Quản lý phân tầng"),
            ],
        },
        "praise": {
            "zh-TW": "懂得把資產分層隔離，風險控管意識已經很專業了！",
            "en": "Compartmentalizing wallets is a practical, pro-level defense habit!",
            "ja": "資産を分けて管理するリスク分散の考え方、とても実践的です！",
            "vi": "Biết tách lớp ví để quản lý rủi ro là tư duy bảo mật rất thực tế!",
        },
        "q_title": {
            "zh-TW": "隨堂考：平常想要體驗新網站或互動時，較建議怎麼做來降低風險？",
            "en": "Quiz: When exploring new sites or dApps, what helps reduce risk?",
            "ja": "クイズ：新しいサイトやサービスを試すとき、リスクを下げる工夫として適切なのは？",
            "vi": "Câu hỏi: Khi trải nghiệm trang web hoặc dịch vụ mới, cách nào giúp giảm rủi ro?",
        },
        "options": {
            "zh-TW": ["直接用存放全部資產的主力錢包到處簽名", "使用僅放小額資金的日常錢包互動，主力資產分層保管", "把所有幣都放在同一個最常登入的帳號"],
            "en": ["Sign everywhere with your main wallet holding all funds", "Use a small-balance daily wallet and keep core assets separated", "Keep all funds in one single account"],
            "ja": ["全資産が入ったメインウォレットであちこち署名する", "少額用の日常ウォレットで試し、主力資産は分けて保管する", "すべての資産を1つのアカウントにまとめる"],
            "vi": ["Dùng ví chứa toàn bộ tài sản ký duyệt khắp nơi", "Dùng ví số dư nhỏ để tương tác, tách riêng tài sản chính", "Gộp toàn bộ tài sản vào một tài khoản duy nhất"],
        },
        "correct": {
            "zh-TW": "使用僅放小額資金的日常錢包互動，主力資產分層保管",
            "en": "Use a small-balance daily wallet and keep core assets separated",
            "ja": "少額用の日常ウォレットで試し、主力資産は分けて保管する",
            "vi": "Dùng ví số dư nhỏ để tương tác, tách riêng tài sản chính",
        },
    },
    {
        "key": "unit_10",
        "short_label": {"zh-TW": "第10關", "en": "Stg 10", "ja": "第10問", "vi": "Chặng 10"},
        "badge_icon": "📣",
        "accent_hex": "#22c55e",
        "grad_css": "linear-gradient(135deg, #0f172a 0%, #166534 100%)",
        "title": {
            "zh-TW": "查證、留存證據與通報防詐",
            "en": "Verify, Preserve Evidence & Report Scams",
            "ja": "確認・証拠保存・通報による被害拡大防止",
            "vi": "Kiểm chứng, lưu bằng chứng & Báo cáo lừa đảo",
        },
        "concept": {
            "zh-TW": "遇到可疑網址、假冒群組或詐騙對話，先查證再行動；若不幸遇到疑似詐騙，保留對話與交易紀錄並盡快通報查證。",
            "en": "Verify before acting on suspicious links or groups; if fraud is suspected, preserve records and report promptly.",
            "ja": "怪しいURLやグループにはまず確認を徹底し、被害や疑いがある場合はやり取りや履歴を残して早めに相談・通報しましょう。",
            "vi": "Kiểm chứng trước khi hành động với link hoặc nhóm đáng ngờ; nếu nghi ngờ lừa đảo, hãy lưu bằng chứng và báo cáo kịp thời.",
        },
        "story_frames": {
            "zh-TW": [
                ("STEP 1・先查證不急衝", "遇到可疑網址、投資群組或帳號，先查證再決定", "🔎 慢一步更安全"),
                ("STEP 2・留存完整證據", "保留對話紀錄、網址、帳號資訊與交易明細等線索", "📸 證據完整好追蹤"),
                ("STEP 3・通報分享防詐", "及時向官方或防詐管道通報，也能提醒身邊親友", "📣 守護自己也幫到別人"),
                ("防詐口訣", "遇疑先查證、留證據、快通報，防詐先鋒就是你！", "🏆 社群防詐達人"),
            ],
            "en": [
                ("STEP 1 · Verify First", "Check suspicious links, groups, or claims before acting", "🔎 Pause & verify"),
                ("STEP 2 · Keep Evidence", "Save chat logs, URLs, handles, and transaction records", "📸 Preserve details"),
                ("STEP 3 · Report & Share", "Report via official/anti-scam channels and alert peers", "📣 Protect the community"),
                ("Golden Rule", "Verify, preserve evidence & report—be a scam-defense vanguard!", "🏆 Community shield"),
            ],
            "ja": [
                ("STEP 1・まず確認する", "怪しいURLや勧誘を受けたら、行動する前に確認する", "🔎 一呼吸おいて確認"),
                ("STEP 2・証拠を残す", "チャット履歴、URL、アカウント情報、取引記録を保存する", "📸 情報を整理して残す"),
                ("STEP 3・通報と共有", "相談窓口や公式ルートへ通報し、周囲にも注意喚起する", "📣 被害の拡大を防ぐ"),
                ("合言葉", "確認・証拠保存・早めの通報で、みんなで詐欺を防ごう！", "🏆 防犯の担い手に"),
            ],
            "vi": [
                ("STEP 1・Kiểm chứng trước", "Kiểm tra link, nhóm hoặc lời mời đáng ngờ trước khi làm theo", "🔎 Chậm lại để an toàn"),
                ("STEP 2・Lưu bằng chứng", "Giữ lại lịch sử chat, URL, tài khoản và chi tiết giao dịch", "📸 Lưu đầy đủ thông tin"),
                ("STEP 3・Báo cáo & Cảnh báo", "Báo cáo qua kênh chính thức/hỗ trợ và nhắc nhở người thân", "📣 Lan tỏa cảnh giác"),
                ("Khẩu quyết", "Kiểm chứng, lưu bằng chứng và báo cáo kịp thời—bạn là lá chắn số!", "🏆 Người gác cổng số"),
            ],
        },
        "praise": {
            "zh-TW": "查證、留證與通報全到位，你已經具備防詐先鋒官的實力！",
            "en": "Verifying, saving evidence, and reporting—true anti-scam vanguard skills!",
            "ja": "確認・証拠保存・通報の流れがバッチリ！心強い防御力です！",
            "vi": "Kiểm chứng, lưu bằng chứng và báo cáo đầy đủ—bạn đã sẵn sàng bảo vệ cộng đồng!",
        },
        "q_title": {
            "zh-TW": "隨堂考：發現可疑的假冒投資連結或疑似詐騙訊息時，下列哪一組行動最完整？",
            "en": "Quiz: When encountering a suspicious investment link or likely scam message, which action set is best?",
            "ja": "クイズ：不審な投資リンクや詐欺が疑われるメッセージを見つけたとき、最も適切な行動の組み合わせは？",
            "vi": "Câu hỏi: Khi gặp liên kết đầu tư đáng ngờ hoặc tin nhắn nghi lừa đảo, nhóm hành động nào phù hợp nhất?",
        },
        "options": {
            "zh-TW": ["直接轉發給大家看熱鬧", "先查證不輕信、妥善留存對話與網址等證據，並及時通報", "把自己的帳號密碼貼到群組請大家幫忙看"],
            "en": ["Forward it around just for fun", "Verify first, preserve chats/URLs/records, and report promptly", "Post your credentials in a group to ask for help"],
            "ja": ["面白半分で周囲に転送する", "まず確認し、履歴やURLなどの証拠を残して早めに通報する", "確認してもらうため自分の認証情報をグループに貼る"],
            "vi": ["Chuyển tiếp cho mọi người xem cho vui", "Kiểm chứng trước, lưu lại tin nhắn/URL/chứng cứ và báo cáo kịp thời", "Đăng thông tin đăng nhập lên nhóm nhờ xem giúp"],
        },
        "correct": {
            "zh-TW": "先查證不輕信、妥善留存對話與網址等證據，並及時通報",
            "en": "Verify first, preserve chats/URLs/records, and report promptly",
            "ja": "まず確認し、履歴やURLなどの証拠を残して早めに通報する",
            "vi": "Kiểm chứng trước, lưu lại tin nhắn/URL/chứng cứ và báo cáo kịp thời",
        },
    },
]

# ==========================================
# 🎓 四階證照設定
# ==========================================
CERT_TIERS = [
    {
        "level": 1,
        "code": "LV1",
        "cost": 50,
        "filenames": ["cert_lv1.png", "lv1.png", "cert1.png", "1.png"],
        "name": {
            "zh-TW": "第一階：數位資產防詐入門證照",
            "en": "Level 1: Digital Asset Anti-Scam Foundations",
            "ja": "第1段階：デジタル資産詐欺対策エントリー認定証",
            "vi": "Cấp 1: Chứng chỉ Nền tảng Phòng chống Lừa đảo Tài sản Số",
        },
        "desc": {
            "zh-TW": "完成基礎防詐微學習與測驗，建立正確的錢包與釣魚防禦觀念。",
            "en": "Completed foundational anti-scam micro-learning and wallet safety checks.",
            "ja": "基礎マイクロ学習とクイズを修了し、ウォレットとフィッシング対策の基本を習得。",
            "vi": "Hoàn thành học vi mô cơ bản và trắc nghiệm, nắm vững nguyên tắc bảo vệ ví.",
        },
    },
    {
        "level": 2,
        "code": "LV2",
        "cost": 150,
        "filenames": ["cert_lv2.png", "lv2.png", "cert2.png", "2.png"],
        "name": {
            "zh-TW": "第二階：進階鏈上風險辨識證照",
            "en": "Level 2: Intermediate On-Chain Risk Identification",
            "ja": "第2段階：オンチェーンリスク識別・中級認定証",
            "vi": "Cấp 2: Chứng chỉ Nhận diện Rủi ro On-Chain Trung cấp",
        },
        "desc": {
            "zh-TW": "熟練辨識假空投、無限授權陷阱與仿冒網域，具備實務防詐判斷力。",
            "en": "Skilled at spotting fake airdrops, unlimited approvals, and lookalike domains.",
            "ja": "偽エアドロップ、無制限承認、類似ドメインを見抜く実践的な判断力を証明。",
            "vi": "Nhận diện thành thạo airdrop giả, cấp quyền không giới hạn và tên miền giả mạo.",
        },
    },
    {
        "level": 3,
        "code": "LV3",
        "cost": 300,
        "filenames": ["cert_lv3.png", "lv3.png", "cert3.png", "3.png"],
        "name": {
            "zh-TW": "第三階：社群防詐先鋒官證照",
            "en": "Level 3: Community Anti-Scam Vanguard",
            "ja": "第3段階：コミュニティ防犯先鋒官・上級認定証",
            "vi": "Cấp 3: Chứng chỉ Tiên phong Chống Lừa đảo Cộng đồng",
        },
        "desc": {
            "zh-TW": "完成高階防詐挑戰與社群查證實作，可協助同儕識別詐騙話術與可疑連結。",
            "en": "Completed advanced anti-scam challenges and peer verification workflows.",
            "ja": "高度な検証チャレンジを修了し、周囲の詐欺リスク低減に貢献できる証。",
            "vi": "Hoàn thành thử thách nâng cao và quy trình kiểm chứng đồng đẳng.",
        },
    },
    {
        "level": 4,
        "code": "LV4",
        "cost": 500,
        "filenames": ["cert_lv4.png", "lv4.png", "cert4.png", "4.png"],
        "name": {
            "zh-TW": "第四階：數位資產資安守護大使證照",
            "en": "Level 4: Digital Asset Security Ambassador",
            "ja": "第4段階：デジタル資産セキュリティアンバサダー認定証",
            "vi": "Cấp 4: Chứng chỉ Đại sứ Bảo mật Tài sản Số",
        },
        "desc": {
            "zh-TW": "累積最高階學習積分，展現全面數位資產素養與社群防詐推廣領導力。",
            "en": "Achieved top learning milestones with full digital asset literacy and outreach leadership.",
            "ja": "最高ランクの学習実績を達成し、リテラシー普及のリーダーシップを示す認定証。",
            "vi": "Đạt mốc học tập cao nhất với năng lực tài sản số toàn diện và lan tỏa phòng vệ.",
        },
    },
]


def find_cert_template_path(tier_obj: dict) -> str | None:
    search_dirs = [CERT_DIR, ASSET_DIR, "."]
    for fn in tier_obj.get("filenames", []):
        for d in search_dirs:
            p = os.path.join(d, fn)
            if os.path.exists(p) and os.path.isfile(p):
                return p
    return None


def load_cert_font(font_size: int):
    for fp in [
        os.path.join(FONT_CACHE_DIR, "NotoSansTC-Bold.ttf"),
        os.path.join(FONT_CACHE_DIR, "NotoSans-Bold.ttf"),
        "C:/Windows/Fonts/msjhbd.ttc",
        "C:/Windows/Fonts/msjh.ttc",
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, font_size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_certificate_image(
    base_img_path: str, student_name: str = "", lang: str = "zh-TW"
) -> bytes:
    """
    載入證照底圖；若使用者有填寫姓名，則在紅框留白處（說明文字下方、認證機構與右下徽章上方）
    以純黑色 (0, 0, 0) 水平置中印出「學員：名字」（或依語系前綴）。未填寫時直接回傳原圖。
    """
    img = Image.open(base_img_path).convert("RGBA")
    name = (student_name or "").strip()

    if name:
        draw = ImageDraw.Draw(img)
        w, h = img.size
        font_size = max(24, int(h * 0.052))
        font = load_cert_font(font_size)

        prefix = CERT_PREFIX.get(lang, "學員：")
        text = f"{prefix}{name}"

        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        x = (w - text_w) // 2
        y = int(h * 0.635) - (text_h // 2)

        # 中間文字使用純黑色 (0, 0, 0)
        draw.text((x, y), text, fill=(0, 0, 0, 255), font=font)

    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


# ==========================================
# 🌐 語系偵測與偏好初始化
# ==========================================
def detect_browser_lang() -> str:
    try:
        headers = st.context.headers
        accept_lang = (headers.get("Accept-Language") or "").lower()
    except Exception:
        accept_lang = ""

    if accept_lang.startswith("vi") or ",vi" in accept_lang:
        return "vi"
    if accept_lang.startswith("ja") or ",ja" in accept_lang:
        return "ja"
    if accept_lang.startswith("en") or ",en" in accept_lang:
        return "en"
    return "zh-TW"


if "lang_choice" not in st.session_state:
    st.session_state["lang_choice"] = "auto"

if "font_choice" not in st.session_state:
    st.session_state["font_choice"] = "auto"

if "visitor_id" not in st.session_state:
    st.session_state["visitor_id"] = "V-" + hashlib.md5(
        f"{os.getpid()}-{datetime.now().timestamp()}".encode()
    ).hexdigest()[:6].upper()

if "points" not in st.session_state:
    st.session_state["points"] = 100

if "completed_units" not in st.session_state:
    st.session_state["completed_units"] = []

if "active_unit_idx" not in st.session_state:
    st.session_state["active_unit_idx"] = 0

if "redeemed_certs" not in st.session_state:
    st.session_state["redeemed_certs"] = []

if "cookie_draws_today" not in st.session_state:
    st.session_state["cookie_draws_today"] = 0

if "cookie_last_date" not in st.session_state:
    st.session_state["cookie_last_date"] = datetime.now().strftime("%Y-%m-%d")

if "cookie_history" not in st.session_state:
    st.session_state["cookie_history"] = []

if "pending_cookie_reveal" not in st.session_state:
    st.session_state["pending_cookie_reveal"] = None

today_str = datetime.now().strftime("%Y-%m-%d")
if st.session_state["cookie_last_date"] != today_str:
    st.session_state["cookie_last_date"] = today_str
    st.session_state["cookie_draws_today"] = 0

# ==========================================
# 🗄️ 資料庫初始化（防詐網址與留言牆）
# ==========================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS scam_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_id TEXT,
            url TEXT,
            risk_level TEXT,
            reason TEXT,
            comment TEXT,
            created_at TEXT
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


def analyze_url_risk(target_url: str) -> tuple[str, str]:
    raw = (target_url or "").strip()
    if not raw:
        return "低風險", "未輸入網址"
    check_str = raw if "://" in raw else f"https://{raw}"
    parsed = urlparse(check_str)
    host = (parsed.hostname or "").lower()
    full_lower = check_str.lower()

    high_keywords = [
        "airdrop",
        "claim-reward",
        "free-mint",
        "seed-phrase",
        "wallet-connect",
        "metamask-auth",
        "bonus-usdt",
        "guaranteed",
    ]
    med_keywords = ["telegram", "discord.gg", "bit.ly", "tinyurl", "login", "verify", "reward"]

    if "xn--" in host or any(k in full_lower for k in high_keywords):
        return "高風險", "偵測到疑似釣魚關鍵字或 Punycode 相似網域特徵，請勿連接錢包或輸入助記詞。"
    if any(k in full_lower for k in med_keywords) or len(host) > 35:
        return "中風險", "網址包含短網址、登入/驗證字眼或較長網域，建議先與官方公告交叉核對。"
    return "低風險", "未見明顯高危釣魚關鍵字，但仍請確認網域拼字與簽署內容後再操作。"


# ==========================================
# 🎨 頂部列與偏好設定
# ==========================================
current_lang = (
    detect_browser_lang()
    if st.session_state["lang_choice"] == "auto"
    else st.session_state["lang_choice"]
)
t = I18N.get(current_lang, I18N["zh-TW"])

font_scale_map = {
    "auto": "clamp(15px, 1.05vw, 17px)",
    "small": "14px",
    "medium": "16px",
    "large": "19px",
}
active_font_size = font_scale_map.get(st.session_state["font_choice"], "16px")

st.markdown(
    f"""
    <style>
        html, body, [class*="css"] {{
            font-size: {active_font_size};
        }}
        .hero-box {{
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0f766e 100%);
            color: #f8fafc;
            padding: 1.4rem 1.6rem;
            border-radius: 16px;
            margin-bottom: 1rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.18);
        }}
        .hero-box h1 {{
            margin: 0 0 0.35rem 0;
            font-size: 1.65rem;
            color: #ffffff;
        }}
        .hero-sub {{
            margin: 0 0 0.6rem 0;
            color: #cbd5e1;
            font-size: 0.98rem;
        }}
        .hero-tag {{
            display: inline-block;
            background: rgba(255, 255, 255, 0.12);
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            font-size: 0.85rem;
            color: #e2e8f0;
        }}
        .pillar-card {{
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 1.1rem;
            height: 100%;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

top_left, top_right = st.columns([6, 1.5])
with top_right:
    with st.popover(t["pref_btn"], use_container_width=True):
        st.markdown(f"#### {t['pref_title']}")
        new_lang = st.selectbox(
            t["lang_label"],
            options=list(LANG_OPTIONS.keys()),
            format_func=lambda k: LANG_OPTIONS[k],
            index=list(LANG_OPTIONS.keys()).index(st.session_state["lang_choice"]),
            key="lang_selector",
        )
        new_font = st.selectbox(
            t["font_label"],
            options=["auto", "small", "medium", "large"],
            format_func=lambda k: {
                "auto": "Auto",
                "small": "Small",
                "medium": "Medium",
                "large": "Large",
            }[k],
            index=["auto", "small", "medium", "large"].index(st.session_state["font_choice"]),
            key="font_selector",
        )
        if new_lang != st.session_state["lang_choice"] or new_font != st.session_state["font_choice"]:
            st.session_state["lang_choice"] = new_lang
            st.session_state["font_choice"] = new_font
            st.rerun()
        st.caption(t["auto_env_tip"])

# 重新以最新選擇套用語言
current_lang = (
    detect_browser_lang()
    if st.session_state["lang_choice"] == "auto"
    else st.session_state["lang_choice"]
)
t = I18N.get(current_lang, I18N["zh-TW"])

st.markdown(
    f"""
    <div class="hero-box">
        <h1>{html.escape(t["hero_title"])}</h1>
        <p class="hero-sub">{html.escape(t["hero_sub"])}</p>
        <span class="hero-tag">{html.escape(t["hero_tag"])}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# 狀態列
pts = st.session_state["points"]
defense_tier = (
    "LV4 Ambassador"
    if pts >= 500
    else "LV3 Vanguard"
    if pts >= 300
    else "LV2 Defender"
    if pts >= 150
    else "LV1 Starter"
)

m1, m2, m3 = st.columns(3)
m1.metric(t["visitor_label"], st.session_state["visitor_id"])
m2.metric(t["points_label"], f"{pts} {t['pts_unit']}")
m3.metric(t["level_label"], defense_tier)

with st.expander(t["expander_rank"]):
    st.markdown(
        """
        * **短影音微學習闖關**：每完成 1 關隨堂測驗可得 **+50 Coins**（10 關共 500 Coins）。
        * **幸運餅乾盲盒開箱**：每日限開 **3 次**，每次可得 **+30 Coins**。
        * **證照兌換門檻**：LV1（50 Coins）、LV2（150 Coins）、LV3（300 Coins）、LV4（500 Coins）。
        """
    )

# ==========================================
# 🧭 側邊欄導覽
# ==========================================
with st.sidebar:
    st.markdown(f"### {t['sidebar_title']}")
    page = st.radio(t["menu_label"], t["menu_items"], index=0)
    st.divider()
    with st.expander(t["vision_expander"]):
        gemini_key = st.text_input(
            t["vision_key_label"],
            type="password",
            placeholder=t["vision_key_ph"],
        )

# ==========================================
# 1. 專題核心與數位資產素養總覽
# ==========================================
if page == t["menu_items"][0]:
    st.header(t["overview_header"])
    st.markdown(t["overview_intro"])
    st.divider()
    st.subheader(t["overview_essay_title"])
    st.markdown(t["overview_essay_body"])

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="pillar-card">{t["p1_title"]}{t["p1_body"]}</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="pillar-card">{t["p2_title"]}{t["p2_body"]}</div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="pillar-card">{t["p3_title"]}{t["p3_body"]}</div>', unsafe_allow_html=True)

# ==========================================
# 2. 短影音微學習專區 (10關)
# ==========================================
elif page == t["menu_items"][1]:
    st.header(t["video_header"])
    st.markdown(t["video_desc"])

    st.markdown(f"**{t['video_map_title']}**")
    map_cols = st.columns(5)
    for idx, u in enumerate(UNITS_DATA):
        col = map_cols[idx % 5]
        done_mark = "✅ " if u["key"] in st.session_state["completed_units"] else ""
        active_mark = "👉 " if idx == st.session_state["active_unit_idx"] else ""
        lbl = f"{active_mark}{done_mark}{u['short_label'].get(current_lang, u['short_label']['zh-TW'])}"
        if col.button(lbl, key=f"map_btn_{u['key']}", use_container_width=True):
            st.session_state["active_unit_idx"] = idx
            st.rerun()

    st.divider()
    unit = UNITS_DATA[st.session_state["active_unit_idx"]]
    unit_title = unit["title"].get(current_lang, unit["title"]["zh-TW"])
    unit_concept = unit["concept"].get(current_lang, unit["concept"]["zh-TW"])
    frames = unit["story_frames"].get(current_lang, unit["story_frames"]["zh-TW"])

    left_col, right_col = st.columns([1.45, 1])

    with left_col:
        st.subheader(f"{unit['badge_icon']} {unit_title}")
        st.markdown(f"{t['video_concept_prefix']} {unit_concept}", unsafe_allow_html=True)

        # 4 段自動分鏡短片播放器
        slides_json = json.dumps(
            [{"step": s, "desc": d, "tag": g} for s, d, g in frames],
            ensure_ascii=False,
        )
        player_html = f"""
        <div style="background:{unit['grad_css']};color:#fff;border-radius:16px;padding:18px;margin-top:10px;border:1px solid rgba(255,255,255,0.15);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;font-size:0.85rem;opacity:0.9;">
                <span>🎬 {html.escape(t['video_player_tag'])}</span>
                <span id="clipCounter">1 / 4</span>
            </div>
            <div id="clipStep" style="font-size:1.15rem;font-weight:700;margin-bottom:6px;color:#fde68a;"></div>
            <div id="clipDesc" style="font-size:1rem;line-height:1.5;margin-bottom:10px;"></div>
            <div id="clipTag" style="display:inline-block;background:rgba(255,255,255,0.16);padding:4px 10px;border-radius:999px;font-size:0.82rem;margin-bottom:14px;"></div>
            <div style="display:flex;gap:6px;margin-bottom:12px;">
                <div class="seg" onclick="jumpClip(0)" style="flex:1;height:6px;border-radius:999px;background:#fff;cursor:pointer;"></div>
                <div class="seg" onclick="jumpClip(1)" style="flex:1;height:6px;border-radius:999px;background:rgba(255,255,255,0.28);cursor:pointer;"></div>
                <div class="seg" onclick="jumpClip(2)" style="flex:1;height:6px;border-radius:999px;background:rgba(255,255,255,0.28);cursor:pointer;"></div>
                <div class="seg" onclick="jumpClip(3)" style="flex:1;height:6px;border-radius:999px;background:rgba(255,255,255,0.28);cursor:pointer;"></div>
            </div>
            <div style="display:flex;gap:8px;">
                <button id="toggleBtn" onclick="togglePlay()" style="background:#fff;color:#0f172a;border:none;border-radius:8px;padding:6px 12px;font-weight:600;cursor:pointer;">{html.escape(t['video_pause'])}</button>
                <button onclick="jumpClip(0)" style="background:rgba(255,255,255,0.18);color:#fff;border:none;border-radius:8px;padding:6px 12px;cursor:pointer;">{html.escape(t['video_replay'])}</button>
            </div>
        </div>
        <script>
            const slides = {slides_json};
            let cur = 0;
            let playing = true;
            const stepEl = document.getElementById('clipStep');
            const descEl = document.getElementById('clipDesc');
            const tagEl = document.getElementById('clipTag');
            const cntEl = document.getElementById('clipCounter');
            const btnEl = document.getElementById('toggleBtn');
            const segs = document.querySelectorAll('.seg');

            function renderSlide(i) {{
                cur = ((i % slides.length) + slides.length) % slides.length;
                stepEl.textContent = slides[cur].step;
                descEl.textContent = slides[cur].desc;
                tagEl.textContent = slides[cur].tag;
                cntEl.textContent = (cur + 1) + ' / ' + slides.length;
                segs.forEach((s, idx) => {{
                    s.style.background = idx <= cur ? '#ffffff' : 'rgba(255,255,255,0.28)';
                }});
            }}

            function jumpClip(i) {{
                renderSlide(i);
            }}

            function togglePlay() {{
                playing = !playing;
                btnEl.textContent = playing ? {json.dumps(t['video_pause'])} : {json.dumps(t['video_resume'])};
            }}

            renderSlide(0);
            setInterval(() => {{
                if (playing) renderSlide(cur + 1);
            }}, 3200);
        </script>
        """
        components.html(player_html, height=235)

        st.markdown("#### 📝 隨堂測驗")
        q_text = unit["q_title"].get(current_lang, unit["q_title"]["zh-TW"])
        opts = unit["options"].get(current_lang, unit["options"]["zh-TW"])
        correct_ans = unit["correct"].get(current_lang, unit["correct"]["zh-TW"])
        praise_msg = unit["praise"].get(current_lang, unit["praise"]["zh-TW"])

        already_done = unit["key"] in st.session_state["completed_units"]
        if already_done:
            st.success(f"{t['video_passed_msg']}{praise_msg}")
            if st.session_state["active_unit_idx"] < len(UNITS_DATA) - 1:
                next_idx = st.session_state["active_unit_idx"] + 1
                if st.button(f"{t['video_next_prefix']}{next_idx + 1} 關）", key=f"next_{unit['key']}"):
                    st.session_state["active_unit_idx"] = next_idx
                    st.rerun()
            elif len(st.session_state["completed_units"]) == len(UNITS_DATA):
                st.balloons()
                st.info(t["video_all_done"])
        else:
            picked = st.radio(t["video_choose_label"], opts, key=f"radio_{unit['key']}")
            if st.button(t["video_submit_btn"], key=f"submit_{unit['key']}", type="primary"):
                if picked == correct_ans:
                    st.session_state["completed_units"].append(unit["key"])
                    st.session_state["points"] += 50
                    st.rerun()
                else:
                    st.error(t["video_wrong_msg"])

    with right_col:
        st.markdown(t["video_dash_title"])
        cleared_cnt = len(st.session_state["completed_units"])
        st.metric(t["video_dash_metric"], f"{cleared_cnt}{t['video_dash_unit']}")
        st.progress(cleared_cnt / len(UNITS_DATA))
        st.markdown(t["video_dash_info"])

# ==========================================
# 3. 防詐網址審核與留言牆
# ==========================================
elif page == t["menu_items"][2]:
    st.header("🔍 防詐網址審核與社群留言牆")
    st.markdown("輸入可疑網址進行風險初步檢核，並可留下防詐提醒或通報紀錄。")

    with st.form("scam_check_form"):
        input_url = st.text_input("🔗 可疑網址 (URL)", placeholder="https://example-airdrop.xyz/claim")
        input_comment = st.text_area("💬 防詐觀察／留言內容", placeholder="例如：群組有人貼這個連結說可以免費領空投...")
        submitted = st.form_submit_button("🔎 檢測並發布至留言牆", type="primary")

    if submitted:
        risk_lvl, reason_txt = analyze_url_risk(input_url)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            """
            INSERT INTO scam_reports (visitor_id, url, risk_level, reason, comment, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                st.session_state["visitor_id"],
                input_url.strip() or "(僅留言)",
                risk_lvl,
                reason_txt,
                input_comment.strip(),
                now_str,
            ),
        )
        conn.commit()
        conn.close()

        if risk_lvl == "高風險":
            st.error(f"🚨 **{risk_lvl}**：{reason_txt}")
        elif risk_lvl == "中風險":
            st.warning(f"⚠️ **{risk_lvl}**：{reason_txt}")
        else:
            st.success(f"🟢 **{risk_lvl}**：{reason_txt}")

    st.divider()
    st.subheader("📌 最新社群防詐留言紀錄")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT visitor_id, url, risk_level, reason, comment, created_at FROM scam_reports ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()

    if not rows:
        st.info("目前尚無留言紀錄，歡迎送出第一則防詐檢測或提醒！")
    else:
        for vid, r_url, r_lvl, r_reason, r_comment, r_time in rows:
            st.markdown(
                f"**[{html.escape(r_lvl)}]** `{html.escape(r_url)}` — *{html.escape(vid)} · {html.escape(r_time)}*  \n"
                f"{html.escape(r_reason)}"
                + (f"  \n> {html.escape(r_comment)}" if r_comment else "")
            )
            st.markdown("---")

# ==========================================
# 4. 幸運餅乾盲盒開箱
# ==========================================
elif page == t["menu_items"][3]:
    st.header(t["cookie_header"])
    st.markdown(t["cookie_desc"])

    rem = max(0, 3 - st.session_state["cookie_draws_today"])
    st.markdown(t["cookie_station"].format(rem=rem))

    if rem > 0:
        if st.button(t["cookie_btn"], type="primary", use_container_width=True):
            card = random.choice(FORTUNE_CARDS)
            st.session_state["cookie_draws_today"] += 1
            st.session_state["points"] += 30
            entry = {
                "time": datetime.now().strftime("%H:%M:%S"),
                "card": card,
            }
            st.session_state["cookie_history"].insert(0, entry)
            st.session_state["pending_cookie_reveal"] = card
            st.rerun()
    else:
        st.warning(t["cookie_empty_warn"])

    # 兩段式全螢幕開獎 Overlay
    if st.session_state["pending_cookie_reveal"] is not None:
        chosen = st.session_state["pending_cookie_reveal"]
        c_title = get_card_field(chosen, "title", current_lang)
        c_buff = get_card_field(chosen, "buff", current_lang)
        c_desc = get_card_field(chosen, "desc", current_lang)

        overlay_html = f"""
        <div id="gachaOverlay" style="position:fixed;inset:0;z-index:999999;background:rgba(9,13,22,0.92);backdrop-filter:blur(8px);display:flex;align-items:center;justify-content:center;padding:20px;">
            <div id="hbStage" style="text-align:center;color:#fff;">
                <div style="font-size:4.2rem;animation:beat 0.65s infinite alternate;">🥠</div>
                <div style="margin-top:12px;font-size:1.15rem;letter-spacing:1px;color:#fde68a;">♥ ♥ ♥</div>
            </div>
            <div id="cardStage" style="display:none;max-width:420px;width:100%;background:{chosen['grad']};color:#fff;border-radius:24px;padding:28px;text-align:center;box-shadow:0 20px 60px {chosen['glow']};border:2px solid rgba(255,255,255,0.35);">
                <div style="font-size:0.9rem;font-weight:700;opacity:0.95;margin-bottom:8px;">{html.escape(chosen['tier'])}</div>
                <div style="font-size:3.6rem;margin-bottom:10px;">{html.escape(chosen['icon'])}</div>
                <div style="font-size:1.45rem;font-weight:800;margin-bottom:8px;">{html.escape(c_title)}</div>
                <div style="display:inline-block;background:rgba(0,0,0,0.25);padding:4px 12px;border-radius:999px;font-size:0.9rem;margin-bottom:14px;">{html.escape(c_buff)}</div>
                <div style="font-size:0.98rem;line-height:1.55;margin-bottom:22px;">{html.escape(c_desc)}</div>
                <button onclick="closeOverlay()" style="background:#fff;color:#0f172a;border:none;border-radius:12px;padding:10px 24px;font-size:1rem;font-weight:700;cursor:pointer;">OK</button>
            </div>
        </div>
        <style>
            @keyframes beat {{
                from {{ transform: scale(1); }}
                to {{ transform: scale(1.22); }}
            }}
        </style>
        <script>
            setTimeout(() => {{
                const hb = document.getElementById('hbStage');
                const cd = document.getElementById('cardStage');
                if (hb) hb.style.display = 'none';
                if (cd) cd.style.display = 'block';
            }}, 1100);
            function closeOverlay() {{
                const ov = document.getElementById('gachaOverlay');
                if (ov) ov.style.display = 'none';
            }}
        </script>
        """
        components.html(overlay_html, height=440)
        st.session_state["pending_cookie_reveal"] = None

    st.divider()
    st.subheader(t["cookie_result_header"])
    if not st.session_state["cookie_history"]:
        st.info(t["cookie_no_draw"])
    else:
        st.markdown(f"**{t['cookie_history_header']}**")
        for item in st.session_state["cookie_history"]:
            c_obj = item["card"]
            st.markdown(
                f"- `{item['time']}` **{html.escape(c_obj['tier'])}** {html.escape(c_obj['icon'])} "
                f"**{html.escape(get_card_field(c_obj, 'title', current_lang))}** — "
                f"{html.escape(get_card_field(c_obj, 'desc', current_lang))}"
            )

    st.divider()
    st.subheader(t["cookie_pool_header"])
    st.markdown(t["cookie_pool_body"])

# ==========================================
# 5. 積分兌換證照中心
# ==========================================
elif page == t["menu_items"][4]:
    st.header(t["cert_header"])
    st.markdown(t["cert_desc_top"].format(pts=st.session_state["points"]))

    student_name_input = st.text_input(
        t["cert_name_label"],
        value="",
        placeholder="例如：林俊磊 / Min / Sato / Minh",
        key="cert_student_name",
    )

    st.divider()

    for tier_obj in CERT_TIERS:
        lvl = tier_obj["level"]
        cost = tier_obj["cost"]
        t_name = tier_obj["name"].get(current_lang, tier_obj["name"]["zh-TW"])
        t_desc = tier_obj["desc"].get(current_lang, tier_obj["desc"]["zh-TW"])
        is_unlocked = lvl in st.session_state["redeemed_certs"]
        tpl_path = find_cert_template_path(tier_obj)

        col_info, col_action = st.columns([2.4, 1.2])
        with col_info:
            st.markdown(f"### {t_name}")
            st.markdown(t_desc)
            st.caption(f"{t['cert_cost_label']}：{cost} Coins")

        with col_action:
            if is_unlocked:
                st.success(t["cert_redeemed_badge"])
            elif st.session_state["points"] >= cost:
                if st.button(
                    t["cert_redeem_btn"].format(cost=cost),
                    key=f"redeem_lv{lvl}",
                    type="primary",
                    use_container_width=True,
                ):
                    st.session_state["points"] -= cost
                    st.session_state["redeemed_certs"].append(lvl)
                    st.rerun()
            else:
                diff = cost - st.session_state["points"]
                st.button(
                    t["cert_need_more"].format(diff=diff),
                    key=f"lock_lv{lvl}",
                    disabled=True,
                    use_container_width=True,
                )

        if is_unlocked:
            if tpl_path and HAS_PIL:
                rendered_bytes = render_certificate_image(
                    tpl_path,
                    student_name=student_name_input,
                    lang=current_lang,
                )
                st.image(rendered_bytes, caption=t_name, use_container_width=True)
                file_slug = (
                    f"{tier_obj['code']}_{student_name_input.strip()}.png"
                    if student_name_input.strip()
                    else f"{tier_obj['code']}.png"
                )
                st.download_button(
                    label=t["cert_dl_btn"].format(name=tier_obj["code"]),
                    data=rendered_bytes,
                    file_name=file_slug,
                    mime="image/png",
                    key=f"dl_lv{lvl}",
                )
            else:
                st.warning(
                    f"找不到底圖檔案（搜尋路徑：`certificates/`、`assets/`、目前目錄；檔名：{tier_obj['filenames']}）或未安裝 Pillow。"
                )

        st.divider()

# ==========================================
# 6. 團隊成員與 WBS 分工
# ==========================================
elif page == t["menu_items"][5]:
    st.header(t["team_header"])
    st.markdown(t["team_body"])
