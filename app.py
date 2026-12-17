def build_certificate_png(
    cert: dict,
    holder_name: str,
    visitor_id: str,
    cert_code: str,
    issued_at: str,
) -> bytes | None:
    if not HAS_PIL:
        return None

    clean_name = (holder_name or "").strip()

    asset_path = resolve_cert_asset_path(cert.get("asset_file", ""))
    if asset_path and os.path.exists(asset_path):
        try:
            img = Image.open(asset_path).convert("RGB")
            W, H = img.size
            draw = ImageDraw.Draw(img)

            # 只有在使用者「有填寫姓名」時才印上去，且不畫任何框線、不放訪客編號
            if clean_name:
                f_holder = load_font(max(32, int(H * 0.038)), bold=True)
                bbox = draw.textbbox((0, 0), clean_name, font=f_holder)
                tw = bbox[2] - bbox[0]
                th = bbox[3] - bbox[1]

                # 放在英文副標題下方的空白帶（若需微調上下位置，改 0.62 這個數字即可）
                tx = (W - tw) // 2
                ty = int(H * 0.62) - th // 2

                # 直接用證照主色系繪製無框文字
                text_color = cert.get("accent", (15, 23, 42))
                draw.text((tx, ty), clean_name, font=f_holder, fill=text_color)

            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()
        except Exception:
            pass

    # 若找不到底圖時的備援版面
    W, H = 1400, 960
    img = Image.new("RGB", (W, H), cert["paper_top"])
    draw = ImageDraw.Draw(img)
    r1, g1, b1 = cert["paper_top"]
    r2, g2, b2 = cert["paper_bot"]
    for y in range(H):
        ratio = y / max(1, H - 1)
        draw.line(
            [(0, y), (W, y)],
            fill=(int(r1 + (r2 - r1) * ratio), int(g1 + (g2 - g1) * ratio), int(b1 + (b2 - b1) * ratio)),
        )

    draw.rounded_rectangle([32, 32, W - 32, H - 32], radius=26, outline=cert["accent"], width=7)
    draw.rounded_rectangle([52, 52, W - 52, H - 52], radius=20, outline=cert["gold"], width=3)

    f_top = load_font(24, bold=True)
    f_title = load_font(54, bold=True)
    f_holder = load_font(46, bold=True)
    f_desc = load_font(28, bold=False)

    draw.text((100, 86), f"元培醫事科技大學 資訊管理系 · {cert['tier_label']}", font=f_top, fill=cert["accent"])
    draw.text((100, 145), cert["name"]["zh-TW"], font=f_title, fill=cert["accent"])
    draw.line([(100, 232), (W - 100, 232)], fill=cert["gold"], width=4)

    if clean_name:
        draw.text((100, 296), clean_name, font=f_holder, fill=cert["accent"])

    y_d = 415
    for dl in wrap_text_lines(draw, cert["desc"]["zh-TW"], f_desc, W - 220):
        draw.text((100, y_d), dl, font=f_desc, fill=(30, 41, 59))
        y_d += 44

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
