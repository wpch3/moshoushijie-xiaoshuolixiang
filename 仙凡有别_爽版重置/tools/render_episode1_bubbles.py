#!/usr/bin/env python3
"""
《仙凡有别？——道不在题中》第一话 · 漫画对话框与台词自动排版合成工具
严格复刻前作原视频《痛！——仙凡有别，你会如何选择！.mp4》的排版视觉规范：
  1. 旁白框：直角微透白底黑边矩形框（多位于左上或底部留白区）
  2. 男主第一人称台词框：圆角微透白底黑边矩形框（位于中下部）
  3. 角色对话气泡：平滑椭圆白底黑边气泡 + 指向说话人的细长尖尾（2x 超采样抗锯齿）
  4. 选项界面：原版暗化虚化背景 + A/B/C 旧选项 + 碎裂浮现隐藏选项「D：道不在题中。」
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置"
SRC_DIR = os.path.join(ROOT, "export_ready_1080x1620")
OUT_DIR = os.path.join(ROOT, "export_with_bubbles_1080x1620")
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


def draw_narration_box(overlay, lines, x, y, font_size=36, pad_x=28, pad_y=22, anchor="tl"):
    """Square-cornered off-white narration box matching original Shot 01 / 16 / 21."""
    draw = ImageDraw.Draw(overlay)
    font = load_font(FONT_MED, font_size)
    gap = int(14 * SCALE)
    tw, th, _, _ = measure_lines(draw, lines, font, gap)
    bw = tw + pad_x * 2 * SCALE
    bh = th + pad_y * 2 * SCALE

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

    # Clamp neatly inside safe margin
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


def draw_pov_dialogue_box(overlay, lines, cx, cy, font_size=36, pad_x=34, pad_y=24):
    """Slightly rounded white box for First-Person Protagonist ('你') matching Shot 04."""
    draw = ImageDraw.Draw(overlay)
    font = load_font(FONT_MED, font_size)
    gap = int(14 * SCALE)
    tw, th, _, _ = measure_lines(draw, lines, font, gap)
    bw = tw + pad_x * 2 * SCALE
    bh = th + pad_y * 2 * SCALE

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


def draw_speech_bubble(overlay, lines, cx, cy, tail_target=None, font_size=35, pad_x=52, pad_y=40):
    """Classic white oval comic speech bubble with optional crisp pointer tail."""
    draw = ImageDraw.Draw(overlay)
    font = load_font(FONT_MED, font_size)
    gap = int(13 * SCALE)
    tw, th, _, _ = measure_lines(draw, lines, font, gap)
    rx = tw / 2 + pad_x * SCALE
    ry = th / 2 + pad_y * SCALE

    margin = 20 * SCALE
    scx = max(margin + rx, min(cx * SCALE, W * SCALE - margin - rx))
    scy = max(margin + ry, min(cy * SCALE, H * SCALE - margin - ry))

    bbox = [scx - rx, scy - ry, scx + rx, scy + ry]
    border_w = int(2.6 * SCALE)
    fill_col = (255, 255, 253, 242)
    outline_col = (28, 28, 28, 255)

    # First draw tail polygon (filled + outlined), then draw oval fill over seam, then redraw clean seam
    if tail_target is not None:
        tx, ty = tail_target[0] * SCALE, tail_target[1] * SCALE
        ang = math.atan2(ty - scy, tx - scx)
        # Base points slightly inside the ellipse along the direction of tail
        spread = 0.22
        b1x = scx + rx * 0.72 * math.cos(ang - spread)
        b1y = scy + ry * 0.72 * math.sin(ang - spread)
        b2x = scx + rx * 0.72 * math.cos(ang + spread)
        b2y = scy + ry * 0.72 * math.sin(ang + spread)

        # Draw ellipse outline first
        draw.ellipse(bbox, fill=fill_col, outline=outline_col, width=border_w)
        # Draw tail filled + side edges
        draw.polygon([(b1x, b1y), (tx, ty), (b2x, b2y)], fill=fill_col)
        draw.line([(b1x, b1y), (tx, ty)], fill=outline_col, width=border_w)
        draw.line([(b2x, b2y), (tx, ty)], fill=outline_col, width=border_w)
        # Re-fill inner ellipse slightly shrunk to cleanly erase interior tail seam
        shrink = border_w + 1
        draw.ellipse(
            [bbox[0] + shrink, bbox[1] + shrink, bbox[2] - shrink, bbox[3] - shrink],
            fill=fill_col,
        )
    else:
        draw.ellipse(bbox, fill=fill_col, outline=outline_col, width=border_w)

    draw_centered_lines(draw, lines, font, scx, scy - th / 2, gap)


def render_panel(src_name, out_name, elements):
    base = Image.open(os.path.join(SRC_DIR, src_name)).convert("RGBA")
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
    comp.save(os.path.join(OUT_DIR, out_name), "JPEG", quality=95, subsampling=0, optimize=True)


def render_ui_choice_pages():
    """Render 01b (original A/B/C dark choice UI) and 01c (shattered A/B/C -> Hidden Option D)."""
    base = Image.open(os.path.join(SRC_DIR, "01_village_farewell.jpg")).convert("RGBA")
    dark_bg = base.filter(ImageFilter.GaussianBlur(radius=14))
    veil = Image.new("RGBA", (W, H), (22, 24, 22, 188))
    bg = Image.alpha_composite(dark_bg, veil)

    # --- 01b: Original A/B/C Choice UI (matching orig_refs/02_ui_choices.png) ---
    ov = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = load_font(FONT_MED, 44)
    # Option A golden highlight box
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
    p01b.save(os.path.join(OUT_DIR, "01b_ui_old_choices.jpg"), "JPEG", quality=95, subsampling=0, optimize=True)

    # --- 01c: Shattered A/B/C -> Luminous Hidden Option D 「道不在题中。」 ---
    ov2 = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    # Faded cracked remnants of A/B/C
    f_dim = load_font(FONT_MED, 40)
    for ln, y in [("A：等我修炼有成了……", 390), ("B：我要留在这里……", 610), ("C：仙凡有别……", 1040)]:
        d2.text((195 * SCALE, y * SCALE), ln, font=f_dim, fill=(170, 170, 165, 65))

    # Crisp glass-fracture golden-white clear-light crack lines across the old choices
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

    # Subtle glowing halo behind Option D box
    d2.rounded_rectangle(
        [130 * SCALE, 690 * SCALE, 950 * SCALE, 895 * SCALE],
        radius=26 * SCALE,
        fill=(255, 246, 205, 55),
    )
    # Main crisp luminous Option D card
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
    p01c.save(os.path.join(OUT_DIR, "01c_ui_shatter_option_D.jpg"), "JPEG", quality=95, subsampling=0, optimize=True)


# Hand-tuned per-panel layout (zero face overlap, balanced reading flow!)
PANELS_SPEC = [
    ("01_village_farewell.png", "01_village_farewell.png", [
        ("narr", ["若是照着旧日的剧本走，", "无论选哪一条，", "尽头都是阴阳两隔。"], 28, 28, {"anchor": "tl", "font_size": 34}),
        ("bubble", ["快去吧，", "别让仙人等急了。", "记得照顾好自己呀。"], 265, 1120, (420, 880), {"font_size": 34, "pad_x": 44, "pad_y": 36}),
    ]),
    ("02_shatter_old_fate.png", "02_shatter_old_fate.png", [
        ("narr", ["仙凡有别？", "那是困在局里的人，", "给自己画的牢。"], 28, 28, {"anchor": "tl", "font_size": 34}),
        ("bubble", ["阿凡哥……你怎么站着不动呀？", "刚刚好像有风吹过去了。"], 300, 1345, (430, 1140), {"font_size": 31, "pad_x": 42, "pad_y": 32}),
    ]),
    ("03_misty_mountain_path.png", "03_misty_mountain_path.png", [
        ("narr", ["外人只当你是今日才撞了仙缘。", "其实早在四五岁那年，你便在村后大雾里，", "撞见了一处别人永远找不到的山巅。"], 540, 34, {"anchor": "tc", "font_size": 34}),
        ("narr", ["那里没有宗门牌匾，也没有仙师高坐收徒。", "只有一株古松、一座旧亭，和漫天流云。"], 540, 1575, {"anchor": "bc", "font_size": 34}),
    ]),
    ("04_starry_mountain_spring.png", "04_starry_mountain_spring.png", [
        ("narr", ["往后十年，外人怎么找都寻不见那条山路，", "只有你随时能去。"], 540, 34, {"anchor": "tc", "font_size": 34}),
        ("narr", ["池中映的从不是山巅白日，而是星河生灭。", "风声水声，便成了你的经卷。"], 540, 1575, {"anchor": "bc", "font_size": 34}),
    ]),
    ("05_childhood_xiaohe.png", "05_childhood_xiaohe.png", [
        ("narr", ["只是你从不贪恋山中岁月。", "每回日头偏西，总要踩着晚风下山——", "因为山脚路口，总有个小小的人儿在等你。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["阿凡哥，你又跑后山玩啦！", "快吃，我给你偷偷留的热包子！"], 540, 1455, (540, 1265), {"font_size": 33, "pad_x": 46, "pad_y": 32}),
    ]),
    ("06_mist_clears_empty_peak.png", "06_mist_clears_empty_peak.png", [
        ("narr", ["直到十年期满，你再回头望去——", "大雾散尽，山巅什么也没有。", "没有旧亭，也没有什么仙师。"], 28, 28, {"anchor": "tl", "font_size": 34}),
        ("narr", ["只有清风明月，和山脚下炊烟袅袅的小村。"], 540, 1575, {"anchor": "bc", "font_size": 35}),
    ]),
    ("07_warm_flatbread_doorway.png", "07_warm_flatbread_doorway.png", [
        ("narr", ["这十年里，你从未真正离开过村子。", "山上看星河，山下陪她长大。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["刚出锅还热乎着呢！", "你整天往山里跑，", "拿去垫垫肚子吧。"], 845, 225, (695, 425), {"font_size": 28, "pad_x": 36, "pad_y": 28}),
        ("pov", ["不留着路上吃了，", "现在就陪你一起吃。"], 540, 1480, {"font_size": 34}),
    ]),
    ("08_sunset_ricefield_walk.png", "08_sunset_ricefield_walk.png", [
        ("narr", ["山中岁月长，人间烟火暖。", "所谓长生大道，若连身边人都带不走，", "那这仙，不修也罢。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("bubble", ["阿凡哥，走快点呀！", "天黑前我还要给你做晚饭呢！"], 600, 1455, (550, 1255), {"font_size": 33, "pad_x": 46, "pad_y": 32}),
    ]),
    ("09_white_immortal_descends.png", "09_white_immortal_descends.png", [
        ("narr", ["这一日，云端果然落下一位白发仙人，", "目光扫过身旁的小禾，照旧下了那道冰冷判词。"], 540, 30, {"anchor": "tc", "font_size": 32}),
        ("bubble", ["小子，你身具灵根，合该随老夫入宗。", "至于你身旁这村女——全无半点灵根，", "乃彻底凡胎，注定一生无缘仙道。", "仙凡有别，当断则断。"], 540, 1140, (540, 820), {"font_size": 32, "pad_x": 52, "pad_y": 40}),
    ]),
    ("10_sky_trembles_xiaohe_curious.png", "10_sky_trembles_xiaohe_curious.png", [
        ("pov", ["这世间的仙途，", "谁说只能按你们的规矩走？"], 330, 155, {"font_size": 34}),
        ("bubble", ["咦……阿凡哥，", "天上那位神仙，", "怎么好像在发抖呀？"], 650, 1435, (445, 1185), {"font_size": 33, "pad_x": 44, "pad_y": 34}),
    ]),
    ("11_white_immortal_terrified.png", "11_white_immortal_terrified.png", [
        ("bubble", ["这、这是什么气息？！", "绝非金丹，也绝非元婴……", "区区凡村，怎会有如此妖孽？！"], 540, 1255, (540, 980), {"font_size": 31, "pad_x": 66, "pad_y": 38}),
        ("narr", ["他恼羞成怒又惊惧交加，", "不敢再留，当即狼狈遁回云海旧仙门去搬救兵。"], 540, 1580, {"anchor": "bc", "font_size": 32}),
    ]),
    ("12_evil_cultivator_arrives.png", "12_evil_cultivator_arrives.png", [
        ("narr", ["偏在此时，村外闯来负伤邪修——", "正是旧日绝路里，夺走小禾性命的恶徒。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("bubble", ["哈哈哈哈！天助老夫！", "这凡村里竟藏着灵根苗子！", "待本座抽干精血，补全道基——"], 540, 1425, (520, 1180), {"font_size": 33, "pad_x": 48, "pad_y": 36}),
    ]),
    ("13_one_flick_annihilates_evil.png", "13_one_flick_annihilates_evil.png", [
        ("pov", ["太吵了。"], 825, 130, {"font_size": 40, "pad_x": 42, "pad_y": 22}),
        ("narr", ["没有苦战，没有险象环生。", "曾经让凡人绝望到肝肠寸断的灭顶之灾，", "在你指尖，甚至接不住轻轻一弹。"], 38, 1578, {"anchor": "bl", "font_size": 32}),
    ]),
    ("14_reaching_hand_to_xiaohe.png", "14_reaching_hand_to_xiaohe.png", [
        ("bubble", ["阿凡哥……刚才仙人说得对，", "我生来没有灵根，", "本来就修不了仙的……"], 285, 1050, (440, 790), {"font_size": 29, "pad_x": 40, "pad_y": 32}),
        ("pov", ["没有灵根？那是他们没本事。", "把手给我——", "他们苦修一辈子才敢奢望的长生，我一念就能给你。"], 540, 1475, {"font_size": 31}),
    ]),
    ("15_xiaohe_immortal_transformation.png", "15_xiaohe_immortal_transformation.png", [
        ("narr", ["清光落下的刹那，漫天灵霞涌入村口。", "粗布旧衫化作月白鎏金仙衣，赤金莲纹在眉心悄然绽放。"], 540, 18, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
        ("narr", ["无需什么天赐灵根，也不必苦修炼气筑基——", "百年凡胎，在你一念之间，一步成仙。"], 540, 1585, {"anchor": "bc", "font_size": 32, "pad_y": 18}),
    ]),
    ("16_floating_above_village.png", "16_floating_above_village.png", [
        ("bubble", ["阿凡哥……我怎么觉得，", "身子轻得像真的要飞起来啦！"], 295, 165, (425, 360), {"font_size": 30, "pad_x": 40, "pad_y": 30}),
        ("pov", ["牵好我的手。", "你在村里抬头看了十几年天，", "今日我带你真正上云海走一遭。"], 540, 1485, {"font_size": 31}),
    ]),
    ("16b_white_immortal_summons_sect.png", "16b_white_immortal_summons_sect.png", [
        ("narr", ["可刚踏入云海，方才在村口颜面扫地的白发仙人，", "竟已搬来本宗长老半路截杀，捏碎传讯玉符召动全宗！"], 540, 22, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 14}),
        ("bubble", ["诸位长老，就是这狂徒！", "羞辱老夫不说，还妄动邪法点无灵根凡女成仙、", "坏我仙门千年铁律！速启护山大阵拦下！"], 540, 1435, (540, 1135), {"font_size": 28, "pad_x": 68, "pad_y": 36}),
    ]),
    ("17_old_immortal_sect_gate.png", "17_old_immortal_sect_gate.png", [
        ("narr", ["玉符既碎，前方云海旧仙门钟声大作。", "数十位金丹、元婴长老闻讯御剑齐出，", "直接升起护山大阵横空围杀！"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("bubble", ["狂徒止步！此女本是毫无灵根的凡胎，", "竟敢坏我仙凡铁律、辱我宗门长老！", "速速束手就擒，否则大阵格杀勿论！"], 540, 1435, (540, 1130), {"font_size": 29, "pad_x": 68, "pad_y": 38}),
    ]),
    ("18_sleeve_shatters_swords.png", "18_sleeve_shatters_swords.png", [
        ("narr", ["你牵着小禾，步子都没停一下，", "只是漫不经心挥了挥袖子。"], 540, 30, {"anchor": "tc", "font_size": 34}),
        ("narr", ["号称能诛杀元婴的护山大阵寸寸瓦解，", "漫天飞剑尽作流萤。"], 540, 1578, {"anchor": "bc", "font_size": 34}),
    ]),
    ("19_splitting_immortal_gate.png", "19_splitting_immortal_gate.png", [
        ("narr", ["一道清光冲天而起，", "矗立千年的旧仙门石牌坊当众裂作两半。"], 28, 28, {"anchor": "tl", "font_size": 33}),
        ("pov", ["是你们先拿“仙凡有别”拦路拔剑——", "那这旧规矩，今日便别留了。"], 400, 1475, {"font_size": 33}),
    ]),
    ("20_nine_heavens_purple_lightning.png", "20_nine_heavens_purple_lightning.png", [
        ("narr", ["苍穹震怒，曾让无数修士灰飞烟灭、", "也曾将旧日里的你劈得骨碎筋折的九霄紫雷，", "轰然压下。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("bubble", ["阿凡哥……这雷好凶，", "咱们没事吧？"], 765, 1455, (585, 1260), {"font_size": 33, "pad_x": 44, "pad_y": 32}),
    ]),
    ("21_lightning_turns_to_petals.png", "21_lightning_turns_to_petals.png", [
        ("narr", ["你笑着抬手一拂。", "漫天狂暴神雷竟温顺散开，化作漫天金雨与流光花瓣，", "在云端为她铺出一条通天大道。"], 540, 28, {"anchor": "tc", "font_size": 31}),
        ("pov", ["不过是一场烟花罢了。", "看好了，别眨眼。"], 320, 1465, {"font_size": 35}),
    ]),
    ("22_xiaohe_laughs_above_humbled_sect.png", "22_xiaohe_laughs_above_humbled_sect.png", [
        ("bubble", ["噗嗤……阿凡哥，", "原来天上的雷，", "也没传说里那么吓人嘛！"], 830, 175, (680, 365), {"font_size": 28, "pad_x": 36, "pad_y": 28}),
        ("narr", ["身后是鸦雀无声、道心碎裂的旧仙门。", "从此以后，这天地间再无人敢在她面前提一句“仙凡有别”。"], 540, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("23_walking_into_star_sea.png", "23_walking_into_star_sea.png", [
        ("narr", ["穿过最后一层云海，", "脚下是万里清风，前方是无边星河。"], 28, 30, {"anchor": "tl", "font_size": 34}),
        ("narr", ["这一次，没有百年荒墓枯等，", "没有血染村道，也没有忍痛断情。"], 540, 1575, {"anchor": "bc", "font_size": 34}),
    ]),
    ("24_interlocked_hands_closeup.png", "24_interlocked_hands_closeup.png", [
        ("narr", ["曾经那条怎么选都是痛的死局，", "如今终于由你亲手写下了新的开头。"], 540, 1565, {"anchor": "bc", "font_size": 35}),
    ]),
    ("25_finale_starry_smile.png", "25_finale_starry_smile.png", [
        ("bubble", ["阿凡哥，天这么大……", "咱们接下来，先去哪儿呀？"], 540, 108, None, {"font_size": 31, "pad_x": 42, "pad_y": 24}),
        ("pov", ["天大地大。", "你想去哪儿，我们就去哪儿。"], 540, 1500, {"font_size": 34, "pad_y": 18}),
    ]),
]

if __name__ == "__main__":
    render_ui_choice_pages()
    for src, out, elems in PANELS_SPEC:
        render_panel(src.replace(".png", ".jpg"), out.replace(".png", ".jpg"), elems)
    print(f"Rendered {len(PANELS_SPEC) + 2} comic-bubble pages into {OUT_DIR}!")
