#!/usr/bin/env python3
"""
《爽！——仙凡有别，这一次我来制作真结局！》第三话（东海日出与重返故村 · 三部曲大结局）
漫画对话框与台词自动排版合成工具（16 页完整成片版 + 16 页无字纯净原画版）
采用精确椭圆包含求解器（零文字溢出）+ 标准 Web 基线 JPG 导出。
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

EP3_ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置/第三话"
RAW_DIR = os.path.join(EP3_ROOT, "panels")
CLEAN_DIR = os.path.join(EP3_ROOT, "export_ready_1080x1620")
OUT_DIR = os.path.join(EP3_ROOT, "export_with_bubbles_1080x1620")
os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_MED = "/tmp/noto_sparse/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Medium.otf"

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
            y_cursor = -th / 2
            for lw, lh in zip(widths, heights):
                x_half = lw / 2 + safe_x
                y_outer = max(abs(y_cursor - safe_y), abs(y_cursor + lh + safe_y))
                assert (x_half / rx) ** 2 + (y_outer / ry) ** 2 <= 0.88, f"Overflow on {lines}"
                y_cursor += lh + gap
            return font, gap, th, rx, ry, fs
        fs -= 1
    raise RuntimeError(f"Could not fit bubble text cleanly: {lines}")


def draw_narration_box(overlay, lines, x, y, font_size=33, pad_x=26, pad_y=20, anchor="tl"):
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


def draw_pov_dialogue_box(overlay, lines, cx, cy, font_size=33, pad_x=32, pad_y=22):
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


def draw_speech_bubble(overlay, lines, cx, cy, tail_target=None, font_size=31, pad_x=66, pad_y=36):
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
    img_rgb.save(path, "JPEG", quality=92, subsampling=2, optimize=True)


PANELS_SPEC = [
    ("E3_01_departing_for_east_sea.png", "01_departing_for_east_sea.jpg", [
        ("narr", ["翌日清晨，霞光初透云海。", "你刚牵起小禾的手，她便兴冲冲指向东方天际。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["阿凡哥，快走呀！", "听说东海的日出可亮啦，", "去晚了太阳公公就要爬高啦！"], 345, 1425, (530, 1185), {"font_size": 28, "pad_x": 62, "pad_y": 36}),
    ]),
    ("E3_02_dragon_king_welcoming.png", "02_dragon_king_welcoming.jpg", [
        ("narr", ["刚踏入东海云空，碧波骤然分作两道——", "老东海龙王竟率满宫水族诚惶诚恐捧着明珠伏海迎驾。"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("bubble", ["小龙不知尊上与仙子大驾光临！", "已备下龙宫夜明珠百斛，恭请二位入宫一叙！"], 540, 1345, (540, 1150), {"font_size": 27, "pad_x": 64, "pad_y": 34}),
        ("pov", ["免了。我们只是顺路看个日出，别挡着太阳。"], 540, 1525, {"font_size": 31, "pad_y": 18}),
    ]),
    ("E3_03_east_sea_sunrise_together.png", "03_east_sea_sunrise_together.jpg", [
        ("narr", ["遣散了浩荡龙宫仪仗，你们并肩坐在云海环绕的青石海礁上，", "静静看着一轮淡金朝阳跃出海面。"], 540, 26, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥你看，海面都在发光呢！", "比我梦里见过的还要好看百倍！"], 345, 1455, (560, 1175), {"font_size": 28, "pad_x": 62, "pad_y": 34}),
    ]),
    ("E3_04_kunlun_snow_lotus_hairpin.png", "04_kunlun_snow_lotus_hairpin.jpg", [
        ("pov", ["这昆仑雪莲清清凉凉的，配你正好。"], 540, 108, {"font_size": 32, "pad_y": 18}),
        ("bubble", ["嘿嘿……那我可要戴一辈子，", "绝对不摘下来！"], 385, 1465, (505, 1210), {"font_size": 29, "pad_x": 60, "pad_y": 32}),
    ]),
    ("E3_05_thinking_of_home_village.png", "05_thinking_of_home_village.jpg", [
        ("narr", ["踏云归途经过熟悉的青翠山谷，小禾望着云下袅袅炊烟，眼底泛起温柔怀念。"], 540, 14, {"anchor": "tc", "font_size": 26, "pad_x": 18, "pad_y": 11}),
        ("bubble", ["阿凡哥……咱们许久没回老村子看看啦。", "顺路下去逛一逛，好不好？"], 540, 1455, (540, 1190), {"font_size": 28, "pad_x": 62, "pad_y": 34}),
    ]),
    ("E3_06_village_reborn_paradise.png", "06_village_reborn_paradise.jpg", [
        ("narr", ["落回故村，昔日荒凉泥路早已铺上青石、开满桃花；", "茅草陋室化作整洁瓦房，稻浪翻金，风调雨顺。"], 540, 26, {"anchor": "tc", "font_size": 30}),
        ("narr", ["旧天碑抹平后的新神仙时代，", "早已如春雨般无声润泽了这片人间故土。"], 540, 1580, {"anchor": "bc", "font_size": 32}),
    ]),
    ("E3_07_xiaohe_happy_watching_villagers.png", "07_xiaohe_happy_watching_villagers.jpg", [
        ("narr", ["桃花树下，乡亲们满载丰收而归，孩童在暖阳里追逐彩蝶，", "再无人受灾荒与仙凡欺压之苦。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥你看，大家现在都过得这么好……", "我心里真欢喜！"], 540, 1465, (520, 1185), {"font_size": 28, "pad_x": 62, "pad_y": 34}),
    ]),
    ("E3_08_returning_to_fate_crossroads.png", "08_returning_to_fate_crossroads.jpg", [
        ("narr", ["牵着手漫步到村口那条熟悉的分岔路口——", "正是当年一切命运开始的起点。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("narr", ["忽然间，一缕清冷微风拂过路面，", "半空中竟悄然浮起几道淡淡的银灰水墨雾痕。"], 370, 1578, {"anchor": "bc", "font_size": 30}),
    ]),
    ("E3_09_echoes_of_three_old_fates.png", "09_echoes_of_three_old_fates.jpg", [
        ("narr", ["银灰雾气化作三道模糊而孤寂的旧日残影——", "荒草孤碑、冷雨空路、白发独望云海的老去背影。"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("narr", ["那是被你亲手改写之前，", "三条原本注定阴阳两隔的旧梦余烬。"], 540, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E3_10_xiaohe_senses_old_sorrow.png", "10_xiaohe_senses_old_sorrow.jpg", [
        ("narr", ["小禾怔怔望着那片恍若隔世的灰暗残影，", "眼眶莫名微微泛红，下意识攥紧了你的衣袖。"], 28, 28, {"anchor": "tl", "font_size": 30}),
        ("bubble", ["阿凡哥……我明明不记得那些事，", "可为什么心里忽然空落落的，", "好像……差点就要永远失去你了……"], 425, 1425, (490, 1160), {"font_size": 27, "pad_x": 62, "pad_y": 36}),
    ]),
    ("E3_11_dispersing_old_dreams_into_petals.png", "11_dispersing_old_dreams_into_petals.jpg", [
        ("narr", ["你握紧她温热的手，对着半空那三道旧梦残影轻轻一拂袖——", "所有悲欢遗憾刹那碎作漫天暖金萤火与桃花瓣，彻底消散！"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("pov", ["都是些早就作废的旧梦罢了。", "有我在，那些事，一辈子都不会发生。"], 375, 1485, {"font_size": 31}),
    ]),
    ("E3_12_xiaohe_relieved_smile_sunlight.png", "12_xiaohe_relieved_smile_sunlight.jpg", [
        ("narr", ["漫天花雨落地，阴霾散尽，", "村口只剩最明媚干净的阳光与春风。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["嗯！那些难过的梦，", "再也不会回来啦！"], 345, 1465, (495, 1185), {"font_size": 30, "pad_x": 60, "pad_y": 32}),
    ]),
    ("E3_13_home_courtyard_dinner.png", "13_home_courtyard_dinner.jpg", [
        ("narr", ["傍晚回到修葺一新的老屋小院，", "一桌热气腾腾的家常菜与金黄大圆饼香气扑鼻。"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("bubble", ["不管走过多少九重天、看过多少东海日出，", "回到小院吃口热饭，还是最踏实呀。"], 540, 1475, None, {"font_size": 27, "pad_x": 64, "pad_y": 32}),
    ]),
    ("E3_14_leaving_village_lantern_night.png", "14_leaving_village_lantern_night.jpg", [
        ("narr", ["夜幕降临，你们携手轻踏晚风重返云海。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("narr", ["脚下故村亮起绵延万里的暖黄灯火，", "点点祈福天灯悠悠升入星河。"], 365, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E3_15_moon_boat_starry_river.png", "15_moon_boat_starry_river.jpg", [
        ("bubble", ["阿凡哥，你说咱们这盏灯，", "会飘到哪儿去呀？"], 335, 225, (435, 495), {"font_size": 29, "pad_x": 58, "pad_y": 32}),
        ("pov", ["飘去明天，飘去往后的岁岁年年。"], 375, 1495, {"font_size": 33, "pad_y": 20}),
    ]),
    ("E3_16_trilogy_grand_finale.png", "16_trilogy_grand_finale.jpg", [
        ("bubble", ["阿凡哥，有你在真好呀。"], 540, 108, None, {"font_size": 34, "pad_x": 66, "pad_y": 26}),
        ("narr", ["从村口一念破局，到九天云端相守——", "这一世，再无痛处，唯有圆满。"], 540, 1578, {"anchor": "bc", "font_size": 32}),
    ]),
]


def export_clean_and_render():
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

    print(f"Exported {len(PANELS_SPEC)} clean JPGs + rendered {len(PANELS_SPEC)} comic-bubble JPGs for Episode 3 (0 overflows)!")


def build_qa_sheets():
    tw, th = 360, 540
    for idx, sl in enumerate([(0, 8), (8, 16)], start=1):
        sheet = Image.new("RGB", (tw * 4, th * 2), (24, 24, 28))
        for i, (_, out_name, _) in enumerate(PANELS_SPEC[sl[0]:sl[1]]):
            im = Image.open(os.path.join(OUT_DIR, out_name)).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((i % 4) * tw, (i // 4) * th))
        sheet.save(f"/tmp/ep3_fixed_qa_{idx}.jpg", "JPEG", quality=92)
    print("Built /tmp/ep3_fixed_qa_1.jpg and /tmp/ep3_fixed_qa_2.jpg")


if __name__ == "__main__":
    export_clean_and_render()
    build_qa_sheets()
