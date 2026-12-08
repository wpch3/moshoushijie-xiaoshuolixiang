#!/usr/bin/env python3
"""
《爽！——仙凡有别，这一次我来制作真结局！》新第三话（真·A / B / C 线 各自重塑完全版）
全 36 页（36 页带对话框成片 + 34 页无字纯净原画 + 3 张互动三选一 UI 变体）自动排版合成工具
采用精确椭圆包含求解器（零文字溢出）+ 自动裁净源图黑边 + 2x 超采样抗锯齿 + 标准 Web 基线 JPG 导出。
"""

import os
import glob
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

EP3_ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置/第三话"
RAW_DIR = os.path.join(EP3_ROOT, "panels")
CLEAN_DIR = os.path.join(EP3_ROOT, "export_ready_1080x1620")
OUT_DIR = os.path.join(EP3_ROOT, "export_with_bubbles_1080x1620")
os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_MED = "/tmp/noto_sparse/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Medium.otf"
FONT_BOLD = "/tmp/noto_sparse/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Bold.otf"

W, H = 1080, 1620
SCALE = 2


def load_font(path, size):
    return ImageFont.truetype(path, int(size * SCALE))


def measure_lines(draw, lines, font, line_gap):
    widths, heights = [], []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        widths.append(bbox[2] - bbox[0])
        heights.append(bbox[3] - bbox[1])
    max_w = max(widths) if widths else 0
    total_h = sum(heights) + line_gap * max(0, len(lines) - 1)
    return max_w, total_h, widths, heights


def draw_centered_lines(draw, lines, font, cx, top_y, line_gap, fill=(24, 24, 24, 255)):
    y = top_y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        draw.text((cx - lw / 2 - bbox[0], y - bbox[1]), line, font=font, fill=fill)
        y += lh + line_gap


def fit_ellipse_bubble(draw, lines, font_size, pad_x, pad_y, max_w_px=W - 44):
    fs = font_size
    while fs >= 21:
        font = load_font(FONT_MED, fs)
        gap = int(max(10, fs * 0.38) * SCALE)
        max_tw, th, widths, heights = measure_lines(draw, lines, font, gap)

        rx = max_tw / 2 + pad_x * SCALE
        ry = th / 2 + pad_y * SCALE
        safe_x = 20 * SCALE
        safe_y = 14 * SCALE

        y_cursor = -th / 2
        worst_e = 0.0
        for lw, lh in zip(widths, heights):
            x_half = lw / 2 + safe_x
            y_outer = max(abs(y_cursor - safe_y), abs(y_cursor + lh + safe_y))
            e = (x_half / rx) ** 2 + (y_outer / ry) ** 2
            if e > worst_e:
                worst_e = e
            y_cursor += lh + gap

        if worst_e > 0.86:
            scale_up = math.sqrt(worst_e / 0.82)
            rx *= scale_up
            ry *= scale_up

        if 2 * rx <= max_w_px * SCALE:
            y_cursor = -th / 2
            for lw, lh in zip(widths, heights):
                x_half = lw / 2 + safe_x
                y_outer = max(abs(y_cursor - safe_y), abs(y_cursor + lh + safe_y))
                assert (x_half / rx) ** 2 + (y_outer / ry) ** 2 <= 0.88, f"Overflow on {lines}"
                y_cursor += lh + gap
            return font, gap, th, rx, ry, fs
        fs -= 1
    raise RuntimeError(f"Could not fit bubble text cleanly: {lines}")


def draw_narration_box(overlay, lines, x, y, font_size=30, pad_x=24, pad_y=16, anchor="tl"):
    draw = ImageDraw.Draw(overlay)
    fs = font_size
    while fs >= 21:
        font = load_font(FONT_MED, fs)
        gap = int(max(10, fs * 0.38) * SCALE)
        tw, th, _, _ = measure_lines(draw, lines, font, gap)
        bw = tw + pad_x * 2 * SCALE
        bh = th + pad_y * 2 * SCALE
        if bw <= (W - 44) * SCALE:
            break
        fs -= 1

    if anchor == "tl":
        x0, y0 = x * SCALE, y * SCALE
    elif anchor == "tc":
        x0, y0 = x * SCALE - bw / 2, y * SCALE
    elif anchor == "bc":
        x0, y0 = x * SCALE - bw / 2, y * SCALE - bh
    elif anchor == "tr":
        x0, y0 = x * SCALE - bw, y * SCALE
    elif anchor == "bl":
        x0, y0 = x * SCALE, y * SCALE - bh
    else:
        x0, y0 = x * SCALE - bw / 2, y * SCALE - bh / 2

    margin = 22 * SCALE
    x0 = max(margin, min(x0, W * SCALE - margin - bw))
    y0 = max(margin, min(y0, H * SCALE - margin - bh))
    x1, y1 = x0 + bw, y0 + bh

    draw.rectangle(
        [x0, y0, x1, y1],
        fill=(252, 252, 250, 238),
        outline=(28, 28, 28, 255),
        width=int(2.5 * SCALE),
    )
    draw_centered_lines(draw, lines, font, (x0 + x1) / 2, y0 + pad_y * SCALE, gap)


def draw_pov_dialogue_box(overlay, lines, cx, cy, font_size=30, pad_x=30, pad_y=18):
    draw = ImageDraw.Draw(overlay)
    fs = font_size
    while fs >= 21:
        font = load_font(FONT_MED, fs)
        gap = int(max(10, fs * 0.38) * SCALE)
        tw, th, _, _ = measure_lines(draw, lines, font, gap)
        bw = tw + pad_x * 2 * SCALE
        bh = th + pad_y * 2 * SCALE
        if bw <= (W - 50) * SCALE:
            break
        fs -= 1

    margin = 24 * SCALE
    x0 = max(margin, min(cx * SCALE - bw / 2, W * SCALE - margin - bw))
    y0 = max(margin, min(cy * SCALE - bh / 2, H * SCALE - margin - bh))
    x1, y1 = x0 + bw, y0 + bh

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=int(16 * SCALE),
        fill=(254, 253, 250, 242),
        outline=(28, 28, 28, 255),
        width=int(2.6 * SCALE),
    )
    draw_centered_lines(draw, lines, font, (x0 + x1) / 2, y0 + pad_y * SCALE, gap)


def draw_speech_bubble(overlay, lines, cx, cy, tail_target=None, font_size=28, pad_x=54, pad_y=30):
    draw = ImageDraw.Draw(overlay)
    font, gap, th, rx, ry, _ = fit_ellipse_bubble(draw, lines, font_size, pad_x, pad_y)

    margin = 20 * SCALE
    scx = max(margin + rx, min(cx * SCALE, W * SCALE - margin - rx))
    scy = max(margin + ry, min(cy * SCALE, H * SCALE - margin - ry))

    bbox = [scx - rx, scy - ry, scx + rx, scy + ry]
    border_w = int(2.6 * SCALE)
    fill_col = (255, 255, 253, 244)
    outline_col = (26, 26, 26, 255)

    if tail_target is not None:
        tx, ty = tail_target[0] * SCALE, tail_target[1] * SCALE
        ang = math.atan2(ty - scy, tx - scx)
        spread = 0.20
        b1x = scx + rx * 0.72 * math.cos(ang - spread)
        b1y = scy + ry * 0.72 * math.sin(ang - spread)
        b2x = scx + rx * 0.72 * math.cos(ang + spread)
        b2y = scy + ry * 0.72 * math.sin(ang + spread)

        draw.ellipse(bbox, fill=fill_col, outline=outline_col, width=border_w)
        draw.polygon([(b1x, b1y), (tx, ty), (b2x, b2y)], fill=fill_col)
        draw.line([(b1x, b1y), (tx, ty)], fill=outline_col, width=border_w)
        draw.line([(b2x, b2y), (tx, ty)], fill=outline_col, width=border_w)
        shrink = border_w + 1
        draw.ellipse(
            [bbox[0] + shrink, bbox[1] + shrink, bbox[2] - shrink, bbox[3] - shrink],
            fill=fill_col,
        )
    else:
        draw.ellipse(bbox, fill=fill_col, outline=outline_col, width=border_w)

    draw_centered_lines(draw, lines, font, scx, scy - th / 2, gap)


def draw_ending_banner(overlay, title, cy=1566, font_size=30):
    draw = ImageDraw.Draw(overlay)
    font = load_font(FONT_BOLD, font_size)
    bb = draw.textbbox((0, 0), title, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw = tw + 68 * SCALE
    bh = th + 28 * SCALE
    x0 = W * SCALE / 2 - bw / 2
    y0 = cy * SCALE - bh / 2
    x1, y1 = x0 + bw, y0 + bh
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=int(14 * SCALE),
        fill=(32, 30, 28, 236),
        outline=(232, 206, 126, 255),
        width=int(2.8 * SCALE),
    )
    draw_centered_lines(draw, [title], font, W * SCALE / 2, y0 + 14 * SCALE, 0, fill=(252, 245, 222, 255))


def load_clean_trimmed(raw_name):
    im = Image.open(os.path.join(RAW_DIR, raw_name)).convert("RGB")
    w, h = im.size
    black_bottom = 0
    for y in range(h - 1, -1, -1):
        vals = [im.getpixel((x, y)) for x in range(10, w - 10, 40)]
        if max(max(c) for c in vals) < 12:
            black_bottom += 1
        else:
            break
    if black_bottom > 0:
        crop_h = h - black_bottom
        crop_w = int(round(crop_h * (W / H)))
        left = max(0, (w - crop_w) // 2)
        im = im.crop((left, 0, left + min(w - left, crop_w), crop_h))
    return im.resize((W, H), Image.Resampling.LANCZOS)


def save_web_jpg(img_rgb, path):
    img_rgb.save(path, "JPEG", quality=92, subsampling=2, optimize=True)


def render_choice_ui_page(out_name, active_choice, narr_lines):
    base = load_clean_trimmed("00_shared_village_farewell_v2.png").convert("RGBA")
    dark_bg = base.filter(ImageFilter.GaussianBlur(radius=12))
    veil = Image.new("RGBA", (W, H), (20, 22, 22, 184))
    bg = Image.alpha_composite(dark_bg, veil)

    ov = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = load_font(FONT_MED, 40)
    f_tag = load_font(FONT_BOLD, 34)

    cards = [
        ("A", 300, 560, ["A：小禾，你要照顾好自己。", "     等我修炼有成了，", "     就回来看你。"]),
        ("B", 595, 855, ["B：我不去了。", "     我要留在这里，", "     和你在一起。"]),
        ("C", 890, 1210, ["C：仙凡有别。你这样的凡人，", "     就别再和我攀交情了。", "     我们不是一个世界的人。"]),
    ]

    for key, y0, y1, lines in cards:
        is_active = (key == active_choice)
        if is_active:
            d.rounded_rectangle(
                [100 * SCALE, y0 * SCALE, 980 * SCALE, y1 * SCALE],
                radius=22 * SCALE,
                fill=(54, 48, 24, 228),
                outline=(240, 214, 114, 255),
                width=4 * SCALE,
            )
            txt_col = (254, 250, 232, 255)
        else:
            d.rounded_rectangle(
                [108 * SCALE, y0 * SCALE, 972 * SCALE, y1 * SCALE],
                radius=18 * SCALE,
                fill=(34, 36, 36, 115),
                outline=(150, 150, 146, 110),
                width=2 * SCALE,
            )
            txt_col = (195, 195, 190, 195)

        cy = (y0 + 34) * SCALE
        for ln in lines:
            d.text((146 * SCALE, cy), ln, font=f, fill=txt_col)
            cy += int(66 * SCALE)

    badge_txt = f"《新第三话 · 真·分支 {active_choice} 重塑开启》"
    bb = d.textbbox((0, 0), badge_txt, font=f_tag)
    btw, bth = bb[2] - bb[0], bb[3] - bb[1]
    bx0 = W * SCALE / 2 - (btw + 56 * SCALE) / 2
    by0 = 152 * SCALE
    d.rounded_rectangle(
        [bx0, by0, bx0 + btw + 56 * SCALE, by0 + bth + 26 * SCALE],
        radius=18 * SCALE,
        fill=(38, 34, 24, 232),
        outline=(236, 208, 120, 255),
        width=int(2.5 * SCALE),
    )
    draw_centered_lines(d, [badge_txt], f_tag, W * SCALE / 2, by0 + 13 * SCALE, 0, fill=(252, 244, 212, 255))

    draw_narration_box(ov, narr_lines, 540, 1575, anchor="bc", font_size=30, pad_x=28, pad_y=18)
    comp = Image.alpha_composite(bg, ov.resize((W, H), Image.Resampling.LANCZOS)).convert("RGB")
    save_web_jpg(comp, os.path.join(OUT_DIR, out_name))


# (raw_png, out_jpg, elements, write_clean)
PANELS_SPEC = [
    # ==================== 真·分支 A：十年成约 · 她长成大人，红烛不是心魔 ====================
    ("00_shared_village_farewell_v2.png", "01_A01_choice_A_highlight.jpg", [
        ("ui_choice", "A", [
            "若是当年真的按老剧本选了 A，你随白发仙人踏入山门——",
            "只是这一世，你没打算做那个只会守死规矩的笨弟子。",
        ]),
    ], True),
    ("A02_sect_midnight_enlightenment.png", "02_A02_sect_midnight_enlightenment.jpg", [
        ("narr", [
            "白日里听长老讲那些按部就班耗寿元的吐纳死法；",
            "入夜后，你却绕去后山断崖，在松间星泉里自己琢磨出了真东西。",
        ], 28, 1580, {"anchor": "bl", "font_size": 27, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("A03_first_return_eat_flatbreads.png", "03_A03_first_return_eat_flatbreads.jpg", [
        ("narr", [
            "数年后初次归乡，你没揣着干粮匆匆逃走——",
            "反倒坐在她面前掰开热饼，又悄悄化一缕清气入井，替她洗净病根。",
        ], 540, 18, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 13}),
        ("bubble", ["阿凡哥？！……", "师门真不催你赶路吗？"], 840, 295, (640, 395), {"font_size": 25, "pad_x": 42, "pad_y": 26}),
        ("pov", ["干粮凉了不好吃，趁热，咱俩现在就分着吃掉。"], 540, 1545, {"font_size": 28, "pad_y": 15}),
    ], True),
    ("A04_spring_stream_companionship.png", "04_A04_spring_stream_companionship.jpg", [
        ("narr", [
            "往后每隔两三年，你便下山看她一次。",
            "没有音讯断绝，也没有让她独自守空房。",
        ], 24, 24, {"anchor": "tl", "font_size": 28, "pad_x": 20, "pad_y": 14}),
        ("bubble", ["阿凡哥你看！今年后山的水好甜，", "连野花都开得比往年好看！"], 770, 255, (535, 365), {"font_size": 25, "pad_x": 46, "pad_y": 28}),
    ], True),
    ("A05_ten_years_adult_xiaohe.png", "05_A05_ten_years_adult_xiaohe.jpg", [
        ("narr", [
            "转瞬十年过去，你再踏凡尘。没有风霜摧折，也没有枯等病老——",
            "小禾好好地、健康地长成了从容舒展的大人。",
        ], 540, 20, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 14}),
        ("bubble", [
            "阿凡哥，算着日子你也该回来了。",
            "今年院里的桃子熟得正好，茶也一直给你温在灶上呢。",
        ], 540, 1465, (535, 1275), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
    ], True),
    ("A06_market_stroll_adult.png", "06_A06_market_stroll_adult.jpg", [
        ("pov", ["在外面见了再多仙山，还是陪你逛这条小集市最踏实。"], 540, 74, {"font_size": 28, "pad_y": 14}),
        ("bubble", [
            "少说好听话——",
            "挑点蜜饯带回去，省得你老忘了按时吃饭。",
        ], 560, 1475, (560, 1280), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
    ], True),
    ("A07_courtyard_robes_promise.png", "07_A07_courtyard_robes_promise.jpg", [
        ("bubble", [
            "别替我操心乡邻提亲的事了。",
            "这些衣裳一年一件替你攒着——",
            "我知道你终究会走回我身边。",
        ], 540, 185, (540, 390), {"font_size": 26, "pad_x": 50, "pad_y": 28}),
        ("pov", [
            "这次回宗门，只剩最后一场雷劫要顺手料理。",
            "雷一散，我再不走了——十里红妆回来娶你。",
        ], 540, 1525, {"font_size": 28, "pad_y": 16}),
    ], True),
    ("A08_tribulation_peak_lightning.png", "08_A08_tribulation_peak_lightning.jpg", [
        ("narr", [
            "孤峰绝顶，原本让金丹修士骨碎筋折的元婴九霄大劫，轰然压下。",
        ], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("A09_scattering_tribulation_clouds.png", "09_A09_scattering_tribulation_clouds.jpg", [
        ("narr", [
            "只是对早已自悟大道的你而言，这漫天紫雷不过一吹便散。",
            "至于那道专门拿红烛旧梦勾人自解金丹的心魔劫——",
        ], 540, 24, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 14}),
        ("pov", ["区区幻象，也配拿小禾来考我的道心？"], 380, 1535, {"font_size": 30, "pad_y": 16}),
    ], True),
    ("10_A10_leaving_sect_freely.png" if False else "A10_leaving_sect_freely.png", "10_A10_leaving_sect_freely.jpg", [
        ("bubble", [
            "陆、陆师叔竟一息破了元婴大劫……",
            "还把长老令挂回山门，转身下了山？！",
        ], 415, 360, (665, 595), {"font_size": 25, "pad_x": 48, "pad_y": 28}),
        ("narr", [
            "没有死在四百三十七载的幻境里。",
            "这一次，你亲手摘下仙门枷锁，迎着晨风奔向山脚。",
        ], 34, 1575, {"anchor": "bl", "font_size": 28, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("A11_village_wedding_lanterns.png", "11_A11_village_wedding_lanterns.jpg", [
        ("narr", [
            "山脚下没有蛛网横生的坍塌茅屋，也没有孤单冰冷的后山荒碑。",
            "那座你守了十年的小村，正热热闹闹挂起十里红妆。",
        ], 540, 26, {"anchor": "tc", "font_size": 28, "pad_x": 22, "pad_y": 15}),
    ], True),
    ("A12_real_red_candle_chamber.png", "12_A12_real_red_candle_chamber.jpg", [
        ("narr", [
            "摇曳的红烛依旧，纤尘不染的新房依旧。",
            "只是这一回，手心是热的，眼前绝不再是一场催命的幻梦。",
        ], 540, 24, {"anchor": "tc", "font_size": 28, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("A13_lifting_real_red_veil.png", "13_A13_lifting_real_red_veil.jpg", [
        ("bubble", [
            "阿凡哥……这次，",
            "真的不是我在做梦了吧？",
        ], 295, 1255, (445, 1020), {"font_size": 27, "pad_x": 48, "pad_y": 26}),
        ("pov", ["自己摸摸看，这双手是不是滚烫的。"], 540, 1530, {"font_size": 30, "pad_y": 16}),
    ], True),
    ("A14_ending_A_eternal_toast.png", "14_A14_ending_A_eternal_toast.jpg", [
        ("narr", [
            "当年骗自己饮下的虚妄合欢酒，化作了今夜唇齿余温的真欢。",
            "既共连理，便把往后千万年的长生春色，也一并分她一半。",
        ], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 13}),
        ("banner", "【真·分支 A 结局：十年成约，岁岁不孤】"),
    ], True),

    # ==================== 真·分支 B：红尘烟火 · 虎头鞋与镇杀血煞 ====================
    ("00_shared_village_farewell_v2.png", "15_B01_choice_B_highlight.jpg", [
        ("ui_choice", "B", [
            "若选了 B，你宁可辞去仙缘留在村里陪她过平凡日子。",
            "可谁规定，留在凡尘便只能任人宰割？",
        ]),
    ], False),
    ("B02_immortal_leaves_quiet_dao.png", "16_B02_immortal_leaves_quiet_dao.jpg", [
        ("narr", [
            "白发仙人摇头叹着“好自为之”乘云离去。",
            "可他从来不懂，真正的道，并不只在九天仙宫里。",
        ], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("B03_rice_paddy_cool_water.png", "17_B03_rice_paddy_cool_water.jpg", [
        ("bubble", [
            "快歇歇，喝口凉水吧，阿凡哥！",
            "瞧你汗都流进眼睛里了，我给你擦擦。",
        ], 540, 1345, (535, 1205), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
        ("pov", ["有你在旁，种一辈子地也比做孤家仙人快活。"], 540, 1525, {"font_size": 29, "pad_y": 15}),
    ], True),
    ("B04_village_red_wedding.png", "18_B04_village_red_wedding.jpg", [
        ("narr", [
            "岁岁年年，青梅竹马终成眷侣。",
            "这天，你们在满村乡邻的欢呼祝福里，堂堂正正拜了天地。",
        ], 540, 1575, {"anchor": "bc", "font_size": 29, "pad_x": 24, "pad_y": 15}),
    ], True),
    ("B05_courtyard_pregnancy_news.png", "19_B05_courtyard_pregnancy_news.jpg", [
        ("bubble", [
            "阿凡哥……今天去镇上找郎中瞧过了。",
            "等开春雪化时，家里……就得添一副小碗筷啦！",
        ], 540, 1345, (540, 1190), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
        ("pov", ["添副小碗筷？！往后地里的重活我都包了！"], 540, 1525, {"font_size": 29, "pad_y": 15}),
    ], True),
    ("B06_holding_two_tiger_shoes.png", "20_B06_holding_two_tiger_shoes.jpg", [
        ("bubble", [
            "才刚两个月呢，我就忍不住做好了……",
            "阿凡哥你看，这双虎头鞋是不是备得太早啦？",
        ], 540, 92, (540, 215), {"font_size": 24, "pad_x": 50, "pad_y": 20}),
        ("pov", ["不早，一点都不早。有我在，孩子一定平平安安穿上它。"], 540, 1535, {"font_size": 28, "pad_y": 15}),
    ], True),
    ("B07_evil_cultivator_at_gate.png", "21_B07_evil_cultivator_at_gate.jpg", [
        ("narr", [
            "炊烟刚起，那个原本会毁掉一切的不速之客，如约闯到了院门外。",
        ], 540, 22, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 13}),
        ("bubble", [
            "咦？！这凡村里居然藏着有灵根的苗子？！",
            "哈哈哈——刚好拿你们这户血食，补全老夫道基！",
        ], 540, 1480, (570, 1245), {"font_size": 26, "pad_x": 54, "pad_y": 28}),
    ], True),
    ("B08_shielding_wife_inside_door.png", "22_B08_shielding_wife_inside_door.jpg", [
        ("bubble", ["阿凡哥……外头是谁，怎么有股怪味……"], 540, 94, (540, 225), {"font_size": 26, "pad_x": 48, "pad_y": 22}),
        ("pov", [
            "没事，外头来只伤了腿的野狼嚎叫。",
            "你在屋里看好灶上的汤和虎头鞋，我去去就回。",
        ], 540, 1525, {"font_size": 28, "pad_y": 15}),
    ], True),
    ("B09_one_finger_erases_evil.png", "23_B09_one_finger_erases_evil.jpg", [
        ("pov", ["吵着我娘子和孩子了。散吧。"], 325, 108, {"font_size": 30, "pad_y": 14}),
        ("narr", [
            "没有黑屏溅血，没有怀胎惨死的悲鸣。",
            "区区聚煞邪修，在你隐于农耕烟火悟成的大道前，一指便散。",
        ], 540, 1575, {"anchor": "bc", "font_size": 28, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("B10_safe_lantern_reunion.png", "24_B10_safe_lantern_reunion.jpg", [
        ("bubble", [
            "吓死我了，我还当真有坏人呢……",
            "菜都还热着，快洗手吃饭吧！",
        ], 540, 1480, (540, 1295), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
    ], True),
    ("B11_ending_B_tiger_shoes_spring.png", "25_B11_ending_B_tiger_shoes_spring.jpg", [
        ("narr", [
            "开春雪化时，家里果然添了一副小碗筷。",
            "那双差点没机会穿上的虎头小鞋，终于干干净净踏进了暖春里。",
        ], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 13}),
        ("banner", "【真·分支 B 结局：烟火护妻，小鞋踏春】"),
    ], True),

    # ==================== 真·分支 C：破执百年 · 故乡新饼不再分离 ====================
    ("00_shared_village_farewell_v2.png", "26_C01_choice_C_highlight.jpg", [
        ("ui_choice", "C", [
            "当年若是选了 C，你怕拖累她大好年华，故意说出最伤人的狠话。",
            "可这一次，你还会愚蠢地枯熬一百年再回来吗？",
        ]),
    ], False),
    ("C02_village_cruel_parting.png", "27_C02_village_cruel_parting.jpg", [
        ("narr", [
            "你自以为斩断尘缘便是成全，转身走上了孤冷雪山。",
        ], 540, 22, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
        ("bubble", [
            "……我知道了，阿凡哥。仙凡有别，是我高攀了。",
            "祝阿凡哥……仙途坦荡。",
        ], 540, 1480, (540, 1280), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
    ], True),
    ("C03_snow_mountain_awakening.png", "28_C03_snow_mountain_awakening.jpg", [
        ("narr", [
            "大雪封山的第三年，你忽然停了剑——",
            "把挚爱故人都熬成白骨的破剑诀，不练也罢。你丢开铁牌，雪夜另辟大道。",
        ], 540, 24, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 14}),
    ], True),
    ("C04_canyon_slay_evil_bless_home.png", "29_C04_canyon_slay_evil_bless_home.jpg", [
        ("narr", [
            "数载后峡谷截杀邪修，无需劳烦师叔，你隔空一指便化散魔雾；",
            "顺手拂出一缕太初春意落入远山小村，保了全村风调雨顺、无病无灾。",
        ], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 14}),
    ], True),
    ("C05_refusing_century_edict.png", "30_C05_refusing_century_edict.jpg", [
        ("narr", [
            "宗门长老仍要你苦熬九十载、等故人全化黄土再下山测灵。",
            "你只轻轻一抖，那道死板名册便化作金蝶飞向山门外。",
        ], 540, 22, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 14}),
        ("pov", ["不熬了。我今天就要下山。"], 335, 1525, {"font_size": 30, "pad_y": 16}),
    ], True),
    ("C06_prosperous_new_village.png", "31_C06_prosperous_new_village.jpg", [
        ("narr", [
            "没有一百年那么久，不过十年光景。",
            "在你暗中春风润泽下，当年的穷村早已换作青砖绿树、安居乐业的模样。",
        ], 540, 24, {"anchor": "tc", "font_size": 28, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("C07_under_tree_floral_glimpse.png", "32_C07_under_tree_floral_glimpse.jpg", [
        ("narr", [
            "走到当年常歇脚的大树下，砖墙拐角忽然走出一位穿粉青春裙的姑娘——",
            "那身形、那麻花辫、那步态，一下子撞进你眼底。",
        ], 540, 1575, {"anchor": "bc", "font_size": 28, "pad_x": 22, "pad_y": 14}),
    ], True),
    ("C08_recognition_she_still_here.png", "33_C08_recognition_she_still_here.jpg", [
        ("narr", [
            "没有百年阳寿隔绝，也没有不相识的曾孙后人——",
            "站在这里的，就是活生生、健康长大成人的小禾。",
        ], 540, 22, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 13}),
        ("bubble", [
            "你……怎么回来了？",
            "当年不是说仙凡有别，咱们不是一个世界的人么？",
        ], 540, 1485, (540, 1280), {"font_size": 27, "pad_x": 54, "pad_y": 28}),
    ], True),
    ("C09_confession_tearing_old_lie.png", "34_C09_confession_tearing_old_lie.jpg", [
        ("pov", [
            "当年在村口耍傻说胡话，是我眼拙心笨。",
            "在山顶想了十年，最想吃的，还是你烙的饼。",
        ], 540, 128, {"font_size": 27, "pad_y": 15}),
        ("bubble", [
            "算你还有点良心……这几年村里突然风调雨顺，",
            "少不了你在暗处忙活吧？",
        ], 540, 1480, (540, 1270), {"font_size": 26, "pad_x": 54, "pad_y": 26}),
    ], True),
    ("C10_three_flatbreads_stay_with_you.png", "35_C10_three_flatbreads_stay_with_you.jpg", [
        ("bubble", [
            "刚好烙了三个——还是家里的老手艺。",
            "阿凡哥，这回，还要‘留着路上吃’吗？",
        ], 540, 94, (540, 215), {"font_size": 24, "pad_x": 50, "pad_y": 20}),
        ("pov", ["不留路上吃了。这回哪儿也不去——坐下来，陪你一块儿吃完。"], 540, 1542, {"font_size": 27, "pad_y": 15}),
    ], True),
    ("C11_ending_C_blooming_together.png", "36_C11_ending_C_blooming_together.jpg", [
        ("narr", [
            "没有孤守百年的叹息，也没有忍痛松手的道别。",
            "所谓仙途大道，若能及时回头牵住这双手，本就不必等一百年。",
        ], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 13}),
        ("banner", "【真·分支 C 结局：及时回头，不负今生】"),
    ], True),
]


def export_all():
    for folder in (CLEAN_DIR, OUT_DIR):
        for old_f in glob.glob(os.path.join(folder, "*.jpg")):
            os.remove(old_f)

    clean_count = 0
    for raw_name, out_name, elements, write_clean in PANELS_SPEC:
        im = load_clean_trimmed(raw_name)
        if write_clean:
            save_web_jpg(im, os.path.join(CLEAN_DIR, out_name))
            clean_count += 1

        if elements and elements[0][0] == "ui_choice":
            _, active_choice, narr_lines = elements[0]
            render_choice_ui_page(out_name, active_choice, narr_lines)
            continue

        base = im.convert("RGBA")
        overlay = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
        for elem in elements:
            kind = elem[0]
            if kind == "narr":
                _, lines, x, y, kw = elem
                draw_narration_box(overlay, lines, x, y, **kw)
            elif kind == "pov":
                _, lines, cx, cy, kw = elem
                draw_pov_dialogue_box(overlay, lines, cx, cy, **kw)
            elif kind == "bubble":
                _, lines, cx, cy, tail, kw = elem
                draw_speech_bubble(overlay, lines, cx, cy, tail_target=tail, **kw)
            elif kind == "banner":
                _, title = elem
                draw_ending_banner(overlay, title)

        overlay_1x = overlay.resize((W, H), Image.Resampling.LANCZOS)
        comp = Image.alpha_composite(base, overlay_1x).convert("RGB")
        save_web_jpg(comp, os.path.join(OUT_DIR, out_name))

    print(f"Exported {clean_count} clean JPGs + {len(PANELS_SPEC)} bubble JPGs for Episode 3 (0 overflows)!")


def build_qa_sheets():
    tw, th = 540, 810
    for idx in range(4):
        chunk = PANELS_SPEC[idx * 9:(idx + 1) * 9]
        sheet = Image.new("RGB", (tw * 3, th * 3), (24, 24, 28))
        for i, (_, out_name, _, _) in enumerate(chunk):
            im = Image.open(os.path.join(OUT_DIR, out_name)).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((i % 3) * tw, (i // 3) * th))
        sheet.save(f"/tmp/ep3_v3_qa_{idx + 1}.jpg", "JPEG", quality=92)
    print("Built /tmp/ep3_v3_qa_1.jpg .. _4.jpg")


if __name__ == "__main__":
    export_all()
    build_qa_sheets()
