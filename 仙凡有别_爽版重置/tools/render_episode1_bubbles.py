#!/usr/bin/env python3
"""
《爽！——仙凡有别，这一次我来制作真结局！》第一话 · 漫画对话框与台词自动排版合成工具
功能：
  1. 从 panels/ 无损原画统一导出 26 页 1080x1620 标准 Web 基线 JPG 到 export_ready_1080x1620/
  2. 合成 28 页带原片风格对话框的成片版 JPG 到 export_with_bubbles_1080x1620/
  3. 采用精确椭圆包含数学求解器（Exact Ellipse Containment Solver），保证任意多行台词四角均严格位于气泡轮廓内部，绝不贴边或溢出！
"""

import os
import math
import glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置"
RAW_DIR = os.path.join(ROOT, "panels")
CLEAN_DIR = os.path.join(ROOT, "export_ready_1080x1620")
OUT_DIR = os.path.join(ROOT, "export_with_bubbles_1080x1620")
os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_MED = "/tmp/noto_sparse/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Medium.otf"
FONT_BOLD = "/tmp/noto_sparse/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Bold.otf"

W, H = 1080, 1620
SCALE = 2  # 2x supersampling for razor-sharp bubbles & borders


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
    """Exact ellipse containment solver: mathematically guarantees zero text touching/overflow."""
    fs = font_size
    while fs >= 22:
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
            # Strict mathematical verification
            y_cursor = -th / 2
            for lw, lh in zip(widths, heights):
                x_half = lw / 2 + safe_x
                y_outer = max(abs(y_cursor - safe_y), abs(y_cursor + lh + safe_y))
                assert (x_half / rx) ** 2 + (y_outer / ry) ** 2 <= 0.88, f"Overflow on {lines}"
                y_cursor += lh + gap
            return font, gap, th, rx, ry, fs
        fs -= 1
    raise RuntimeError(f"Could not fit bubble text cleanly: {lines}")


def draw_narration_box(overlay, lines, x, y, font_size=34, pad_x=26, pad_y=20, anchor="tl"):
    draw = ImageDraw.Draw(overlay)
    fs = font_size
    while fs >= 22:
        font = load_font(FONT_MED, fs)
        gap = int(max(11, fs * 0.40) * SCALE)
        tw, th, _, _ = measure_lines(draw, lines, font, gap)
        bw = tw + pad_x * 2 * SCALE
        bh = th + pad_y * 2 * SCALE
        if bw <= (W - 48) * SCALE:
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

    margin = 24 * SCALE
    x0 = max(margin, min(x0, W * SCALE - margin - bw))
    y0 = max(margin, min(y0, H * SCALE - margin - bh))
    x1, y1 = x0 + bw, y0 + bh

    draw.rectangle(
        [x0, y0, x1, y1],
        fill=(252, 252, 250, 236),
        outline=(30, 30, 30, 255),
        width=int(2.5 * SCALE),
    )
    draw_centered_lines(draw, lines, font, (x0 + x1) / 2, y0 + pad_y * SCALE, gap)


def draw_pov_dialogue_box(overlay, lines, cx, cy, font_size=34, pad_x=32, pad_y=22):
    draw = ImageDraw.Draw(overlay)
    fs = font_size
    while fs >= 22:
        font = load_font(FONT_MED, fs)
        gap = int(max(11, fs * 0.40) * SCALE)
        tw, th, _, _ = measure_lines(draw, lines, font, gap)
        bw = tw + pad_x * 2 * SCALE
        bh = th + pad_y * 2 * SCALE
        if bw <= (W - 56) * SCALE:
            break
        fs -= 1

    margin = 28 * SCALE
    x0 = max(margin, min(cx * SCALE - bw / 2, W * SCALE - margin - bw))
    y0 = max(margin, min(cy * SCALE - bh / 2, H * SCALE - margin - bh))
    x1, y1 = x0 + bw, y0 + bh

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=int(16 * SCALE),
        fill=(254, 253, 250, 240),
        outline=(30, 30, 30, 255),
        width=int(2.6 * SCALE),
    )
    draw_centered_lines(draw, lines, font, (x0 + x1) / 2, y0 + pad_y * SCALE, gap)


def draw_speech_bubble(overlay, lines, cx, cy, tail_target=None, font_size=33, pad_x=56, pad_y=36):
    draw = ImageDraw.Draw(overlay)
    font, gap, th, rx, ry, _ = fit_ellipse_bubble(draw, lines, font_size, pad_x, pad_y)

    margin = 20 * SCALE
    scx = max(margin + rx, min(cx * SCALE, W * SCALE - margin - rx))
    scy = max(margin + ry, min(cy * SCALE, H * SCALE - margin - ry))

    bbox = [scx - rx, scy - ry, scx + rx, scy + ry]
    border_w = int(2.6 * SCALE)
    fill_col = (255, 255, 253, 242)
    outline_col = (28, 28, 28, 255)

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


def save_web_jpg(img_rgb, path):
    """Standard baseline 4:2:0 JPEG (fast, 100% compatible with GitHub & all browsers)."""
    img_rgb.save(path, "JPEG", quality=92, subsampling=2, optimize=True)


def render_ui_choice_pages():
    base = Image.open(os.path.join(CLEAN_DIR, "01_village_farewell.jpg")).convert("RGBA")
    dark_bg = base.filter(ImageFilter.GaussianBlur(radius=14))
    veil = Image.new("RGBA", (W, H), (22, 24, 22, 188))
    bg = Image.alpha_composite(dark_bg, veil)

    # --- 01b: Original A/B/C Choice UI ---
    ov = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = load_font(FONT_MED, 44)
    d.rounded_rectangle(
        [120 * SCALE, 375 * SCALE, 960 * SCALE, 645 * SCALE],
        radius=22 * SCALE,
        fill=(48, 46, 26, 210),
        outline=(236, 212, 118, 255),
        width=4 * SCALE,
    )
    a_lines = ["A：小禾，你要照顾好自己。", "     等我修炼有成了，", "     就回来看你。"]
    b_lines = ["B：我不去了。", "     我要留在这里，", "     和你在一起。"]
    c_lines = ["C：仙凡有别。", "     你这样的凡人，", "     就别再和我攀交情了。", "     我们不是一个世界的人。"]

    def draw_left(lines, x, y, fill):
        cy = y * SCALE
        for ln in lines:
            d.text((x * SCALE, cy), ln, font=f, fill=fill)
            cy += int(68 * SCALE)

    draw_left(a_lines, 165, 412, (248, 246, 232, 255))
    draw_left(b_lines, 165, 705, (185, 185, 182, 210))
    draw_left(c_lines, 165, 990, (185, 185, 182, 210))

    p01b = Image.alpha_composite(bg, ov.resize((W, H), Image.Resampling.LANCZOS)).convert("RGB")
    save_web_jpg(p01b, os.path.join(OUT_DIR, "01b_ui_old_choices.jpg"))

    # --- 01c: Shattered A/B/C -> Hidden Option D 「道不在题中。」 ---
    ov2 = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    f_dim = load_font(FONT_MED, 40)
    for ln, y in [("A：等我修炼有成了……", 390), ("B：我要留在这里……", 610), ("C：仙凡有别……", 1040)]:
        d2.text((195 * SCALE, y * SCALE), ln, font=f_dim, fill=(170, 170, 165, 65))

    crack_paths = [
        [(80, 420), (360, 520), (540, 790), (880, 620), (1040, 480)],
        [(140, 960), (420, 820), (540, 790), (760, 940), (980, 1180)],
        [(540, 260), (510, 560), (540, 790), (575, 1080), (520, 1340)],
        [(260, 310), (440, 590), (540, 790)],
        [(840, 330), (670, 610), (540, 790)],
    ]
    for path in crack_paths:
        pts = [(px * SCALE, py * SCALE) for px, py in path]
        d2.line(pts, fill=(248, 240, 200, 95), width=6 * SCALE)
        d2.line(pts, fill=(255, 253, 242, 220), width=2 * SCALE)

    d2.rounded_rectangle(
        [130 * SCALE, 690 * SCALE, 950 * SCALE, 895 * SCALE],
        radius=26 * SCALE,
        fill=(255, 246, 205, 55),
    )
    d2.rounded_rectangle(
        [150 * SCALE, 708 * SCALE, 930 * SCALE, 878 * SCALE],
        radius=20 * SCALE,
        fill=(34, 38, 36, 238),
        outline=(244, 224, 152, 255),
        width=4 * SCALE,
    )
    f_d = load_font(FONT_BOLD, 56)
    txt = "D：道不在题中。"
    bb = d2.textbbox((0, 0), txt, font=f_d)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d2.text(
        ((W * SCALE - tw) / 2 - bb[0], 793 * SCALE - th / 2 - bb[1]),
        txt,
        font=f_d,
        fill=(255, 248, 222, 255),
    )

    p01c = Image.alpha_composite(bg, ov2.resize((W, H), Image.Resampling.LANCZOS)).convert("RGB")
    save_web_jpg(p01c, os.path.join(OUT_DIR, "01c_ui_shatter_option_D.jpg"))


# (raw_png_in_panels, export_jpg_name, elements)
# Reordered 09-13 for 100% seamless dusk->dawn lighting & causal flow:
#   08 Sunset walk -> 09 Dusk evil cultivator -> 10 Dusk one-flick ->
#   11 Next-morning White Immortal descends -> 12 Sky trembles -> 13 White Immortal flees for backup ->
#   14 Immediate next second: Xiao He reacts to "刚才仙人说得对" -> 15 Immortal transformation -> 16 Cloud sea -> 16b Ambush!
PANELS_SPEC = [
    ("P01_village_farewell.png", "01_village_farewell.jpg", [
        ("narr", ["若是照着旧日的剧本走，", "无论选哪一条，", "尽头都是阴阳两隔。"], 28, 28, {"anchor": "tl", "font_size": 34}),
        ("bubble", ["快去吧，", "别让仙人等急了。", "记得照顾好自己呀。"], 265, 1120, (420, 880), {"font_size": 31, "pad_x": 44, "pad_y": 36}),
    ]),
    ("P02_shatter_old_fate.png", "02_shatter_old_fate.jpg", [
        ("narr", ["仙凡有别？", "那是困在局里的人，", "给自己画的牢。"], 28, 28, {"anchor": "tl", "font_size": 34}),
        ("bubble", ["阿凡哥……你怎么站着不动呀？", "刚刚好像有风吹过去了。"], 320, 1365, (430, 1140), {"font_size": 29, "pad_x": 52, "pad_y": 32}),
    ]),
    ("P03_misty_mountain_path.png", "03_misty_mountain_path.jpg", [
        ("narr", ["外人只当你是今日才撞了仙缘。", "其实早在四五岁那年，你便在村后大雾里，", "撞见了一处别人永远找不到的山巅。"], 540, 34, {"anchor": "tc", "font_size": 34}),
        ("narr", ["那里没有宗门牌匾，也没有仙师高坐收徒。", "只有一株古松、一座旧亭，和漫天流云。"], 540, 1575, {"anchor": "bc", "font_size": 34}),
    ]),
    ("P04_starry_mountain_spring.png", "04_starry_mountain_spring.jpg", [
        ("narr", ["往后十年，外人怎么找都寻不见那条山路，", "只有你随时能去。"], 540, 34, {"anchor": "tc", "font_size": 34}),
        ("narr", ["池中映的从不是山巅白日，而是星河生灭。", "风声水声，便成了你的经卷。"], 540, 1575, {"anchor": "bc", "font_size": 34}),
    ]),
    ("P04b_childhood_xiaohe.png", "05_childhood_xiaohe.jpg", [
        ("narr", ["只是你从不贪恋山中岁月。", "每回日头偏西，总要踩着晚风下山——", "因为山脚路口，总有个小小的人儿在等你。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["阿凡哥，你又跑后山玩啦！", "快吃，我给你偷偷留的热包子！"], 540, 1455, (540, 1265), {"font_size": 31, "pad_x": 52, "pad_y": 32}),
    ]),
    ("P05_mist_clears_empty_peak.png", "06_mist_clears_empty_peak.jpg", [
        ("narr", ["直到十年期满，大道初成，你再回首望去——", "大雾散尽，当年那座旧亭与星泉，也悄然无踪。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("narr", ["山巅只余一株古松、一缕清风，和山脚下炊烟袅袅的小村。"], 540, 1575, {"anchor": "bc", "font_size": 32}),
    ]),
    ("P06_warm_flatbread_doorway.png", "07_warm_flatbread_doorway.jpg", [
        ("narr", ["这十年里，你从未真正离开过村子。", "山上看星河，山下陪她长大。"], 28, 28, {"anchor": "tl", "font_size": 30}),
        ("bubble", ["刚出锅还热乎着呢！", "你整天往山里跑，", "拿去垫垫肚子吧。"], 825, 225, (685, 425), {"font_size": 26, "pad_x": 42, "pad_y": 30}),
        ("pov", ["不留着路上吃了，", "现在就陪你一起吃。"], 540, 1480, {"font_size": 34}),
    ]),
    ("P07_sunset_ricefield_walk.png", "08_sunset_ricefield_walk.jpg", [
        ("narr", ["山中岁月长，人间烟火暖。", "所谓长生大道，若连身边人都带不走，", "那这仙，不修也罢。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("bubble", ["阿凡哥，走快点呀！", "天黑前我还要给你做晚饭呢！"], 600, 1455, (550, 1255), {"font_size": 31, "pad_x": 52, "pad_y": 32}),
    ]),
    ("P11_evil_cultivator_arrives.png", "09_evil_cultivator_arrives.jpg", [
        ("narr", ["就在昨夜暮色刚落时，村口栅栏外骤然闯来一名负伤邪修——", "煞气冲天，阴冷目光瞬间锁死了你们二人。"], 28, 28, {"anchor": "tl", "font_size": 29}),
        ("bubble", ["哈哈哈哈！天助老夫！", "这凡村里竟藏着灵根苗子！", "待本座抽干精血，补全道基——"], 540, 1410, (520, 1150), {"font_size": 30, "pad_x": 58, "pad_y": 36}),
    ]),
    ("P12_one_flick_annihilates_evil.png", "10_one_flick_annihilates_evil.jpg", [
        ("pov", ["太吵了。"], 825, 130, {"font_size": 40, "pad_x": 42, "pad_y": 22}),
        ("narr", ["没有苦战，没有险象环生。", "足以倾覆一座凡村的修仙恶徒，", "在你指尖，连轻轻一弹都接不住。"], 38, 1578, {"anchor": "bl", "font_size": 32}),
    ]),
    ("P08_white_immortal_descends.png", "11_white_immortal_descends.jpg", [
        ("narr", ["次日清晨，便是今日——云端果然落下一位白发仙人。", "目光扫过身旁的小禾，他居高临下，落下一道冰冷判词。"], 540, 30, {"anchor": "tc", "font_size": 30}),
        ("bubble", ["小子，你身具灵根，合该随老夫入宗。", "至于你身旁这村女——全无半点灵根，", "乃彻底凡胎，注定一生无缘仙道。", "仙凡有别，当断则断。"], 540, 1155, (540, 825), {"font_size": 29, "pad_x": 62, "pad_y": 42}),
    ]),
    ("P09_sky_trembles_xiaohe_curious.png", "12_sky_trembles_xiaohe_curious.jpg", [
        ("pov", ["这世间的仙途，", "谁说只能按你们的规矩走？"], 330, 155, {"font_size": 34}),
        ("bubble", ["咦……阿凡哥，", "天上那位神仙，", "怎么好像在发抖呀？"], 665, 1425, (445, 1185), {"font_size": 30, "pad_x": 48, "pad_y": 34}),
    ]),
    ("P10_white_immortal_terrified.png", "13_white_immortal_terrified.jpg", [
        ("bubble", ["这、这是什么气息？！", "绝非金丹，也绝非元婴……", "区区凡村，怎会有如此妖孽？！"], 540, 1235, (540, 965), {"font_size": 29, "pad_x": 60, "pad_y": 38}),
        ("narr", ["他恼羞成怒又惊惧交加，", "不敢再留，当即狼狈遁回云海旧仙门去搬救兵。"], 540, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("P13_reaching_hand_to_xiaohe.png", "14_reaching_hand_to_xiaohe.jpg", [
        ("bubble", ["阿凡哥……刚才仙人说得对，", "我生来没有灵根，", "本来就修不了仙的……"], 300, 1065, (445, 790), {"font_size": 26, "pad_x": 48, "pad_y": 34}),
        ("pov", ["没有灵根？那是他们没本事。", "把手给我——", "他们苦修一辈子才敢奢望的长生，我一念就能给你。"], 540, 1475, {"font_size": 30}),
    ]),
    ("P14_xiaohe_immortal_transformation.png", "15_xiaohe_immortal_transformation.jpg", [
        ("narr", ["清光落下的刹那，漫天灵霞涌入村口。", "粗布旧衫化作月白鎏金仙衣，赤金莲纹在眉心悄然绽放。"], 540, 18, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
        ("narr", ["无需什么天赐灵根，也不必苦修炼气筑基——", "百年凡胎，在你一念之间，一步成仙。"], 540, 1585, {"anchor": "bc", "font_size": 32, "pad_y": 18}),
    ]),
    ("P15_floating_above_village.png", "16_floating_above_village.jpg", [
        ("bubble", ["阿凡哥……我怎么觉得，", "身子轻得像真的要飞起来啦！"], 305, 165, (425, 360), {"font_size": 27, "pad_x": 46, "pad_y": 30}),
        ("pov", ["牵好我的手。", "你在村里抬头看了十几年天，", "今日我带你真正上云海走一遭。"], 540, 1485, {"font_size": 31}),
    ]),
    ("P15b_white_immortal_summons_sect.png", "16b_white_immortal_summons_sect.jpg", [
        ("narr", ["可刚踏入云海，方才在村口颜面扫地的白发仙人，", "竟已搬来本宗长老半路截杀，捏碎传讯玉符召动全宗！"], 540, 22, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
        ("bubble", ["诸位长老，就是这狂徒！", "羞辱老夫不说，还妄动邪法点无灵根凡女成仙、", "坏我仙门千年铁律！速启护山大阵拦下！"], 540, 1425, (540, 1125), {"font_size": 26, "pad_x": 62, "pad_y": 36}),
    ]),
    ("P16_old_immortal_sect_gate.png", "17_old_immortal_sect_gate.jpg", [
        ("narr", ["玉符既碎，前方云海旧仙门钟声大作。", "数十位金丹、元婴长老闻讯御剑齐出，", "直接升起护山大阵横空围杀！"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("bubble", ["狂徒止步！此女本是毫无灵根的凡胎，", "竟敢坏我仙凡铁律、辱我宗门长老！", "速速束手就擒，否则大阵格杀勿论！"], 540, 1420, (540, 1110), {"font_size": 27, "pad_x": 62, "pad_y": 38}),
    ]),
    ("P17_sleeve_shatters_swords.png", "18_sleeve_shatters_swords.jpg", [
        ("narr", ["你牵着小禾，步子都没停一下，", "只是漫不经心挥了挥袖子。"], 540, 30, {"anchor": "tc", "font_size": 34}),
        ("narr", ["号称能诛杀元婴的护山大阵寸寸瓦解，", "漫天飞剑尽作流萤。"], 540, 1578, {"anchor": "bc", "font_size": 34}),
    ]),
    ("P18_splitting_immortal_gate.png", "19_splitting_immortal_gate.jpg", [
        ("narr", ["一道清光冲天而起，", "矗立千年的旧仙门石牌坊当众裂作两半。"], 28, 28, {"anchor": "tl", "font_size": 33}),
        ("pov", ["是你们先拿“仙凡有别”拦路拔剑——", "那这旧规矩，今日便别留了。"], 400, 1475, {"font_size": 33}),
    ]),
    ("P19_nine_heavens_purple_lightning.png", "20_nine_heavens_purple_lightning.jpg", [
        ("narr", ["苍穹震怒，曾让无数金丹元婴灰飞烟灭、", "令三界修士闻风丧胆的九霄紫雷，轰然压下！"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["阿凡哥……这雷好凶，", "咱们没事吧？"], 765, 1455, (585, 1260), {"font_size": 31, "pad_x": 48, "pad_y": 32}),
    ]),
    ("P20_lightning_turns_to_petals.png", "21_lightning_turns_to_petals.jpg", [
        ("narr", ["你笑着抬手一拂。", "漫天狂暴神雷竟温顺散开，化作漫天金雨与流光花瓣，", "在云端为她铺出一条通天大道。"], 540, 28, {"anchor": "tc", "font_size": 31}),
        ("pov", ["不过是一场烟花罢了。", "看好了，别眨眼。"], 320, 1465, {"font_size": 35}),
    ]),
    ("P21_xiaohe_laughs_above_humbled_sect.png", "22_xiaohe_laughs_above_humbled_sect.jpg", [
        ("bubble", ["噗嗤……阿凡哥，", "原来天上的雷，", "也没传说里那么吓人嘛！"], 815, 175, (670, 365), {"font_size": 26, "pad_x": 42, "pad_y": 30}),
        ("narr", ["身后是鸦雀无声、道心碎裂的旧仙门。", "从此以后，这天地间再无人敢在她面前提一句“仙凡有别”。"], 540, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("P22_walking_into_star_sea.png", "23_walking_into_star_sea.jpg", [
        ("narr", ["穿过最后一层云海，", "脚下是万里清风，前方是无边星河。"], 28, 30, {"anchor": "tl", "font_size": 34}),
        ("narr", ["这一次，没有百年荒墓枯等，", "没有血染村道，也没有忍痛断情。"], 540, 1575, {"anchor": "bc", "font_size": 34}),
    ]),
    ("P23_interlocked_hands_closeup.png", "24_interlocked_hands_closeup.jpg", [
        ("narr", ["曾经那条怎么选都是痛的死局，", "如今终于由你亲手写下了新的开头。"], 540, 1565, {"anchor": "bc", "font_size": 35}),
    ]),
    ("P24_finale_starry_smile.png", "25_finale_starry_smile.jpg", [
        ("bubble", ["阿凡哥，天这么大……", "咱们接下来，先去哪儿呀？"], 540, 86, None, {"font_size": 27, "pad_x": 48, "pad_y": 22}),
        ("pov", ["天大地大。", "你想去哪儿，我们就去哪儿。"], 540, 1500, {"font_size": 34, "pad_y": 18}),
    ]),
]


def export_all():
    # Clean previous exports so renamed/reordered files leave zero stale leftovers
    for d in (CLEAN_DIR, OUT_DIR):
        for old in glob.glob(os.path.join(d, "*.jpg")):
            os.remove(old)

    for raw_name, out_name, elements in PANELS_SPEC:
        raw_path = os.path.join(RAW_DIR, raw_name)
        clean_path = os.path.join(CLEAN_DIR, out_name)
        out_path = os.path.join(OUT_DIR, out_name)

        im = Image.open(raw_path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        save_web_jpg(im, clean_path)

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

        overlay_1x = overlay.resize((W, H), Image.Resampling.LANCZOS)
        comp = Image.alpha_composite(base, overlay_1x).convert("RGB")
        save_web_jpg(comp, out_path)

    render_ui_choice_pages()
    print(f"Exported {len(PANELS_SPEC)} clean JPGs + {len(PANELS_SPEC) + 2} comic-bubble JPGs for Episode 1 (0 overflows)!")


def build_qa_sheets():
    files = sorted(glob.glob(os.path.join(OUT_DIR, "*.jpg")))
    tw, th = 360, 540
    for idx, sl in enumerate([(0, 14), (14, len(files))], start=1):
        sub = files[sl[0]:sl[1]]
        cols = 4
        rows = (len(sub) + cols - 1) // cols
        sheet = Image.new("RGB", (tw * cols, th * rows), (24, 24, 28))
        for i, p in enumerate(sub):
            im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
        sheet.save(f"/tmp/ep1_fixed_qa_{idx}.jpg", "JPEG", quality=92)
    print("Built /tmp/ep1_fixed_qa_1.jpg and /tmp/ep1_fixed_qa_2.jpg")


if __name__ == "__main__":
    export_all()
    build_qa_sheets()
