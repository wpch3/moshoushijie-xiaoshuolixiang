#!/usr/bin/env python3
"""
《爽！——仙凡有别，这一次我来制作真结局！》特别番外篇（小暖小寒三界寻礼记）
漫画对话框与台词自动排版合成工具（16 页完整成片版 + 16 页无字纯净原画版）
采用精确椭圆包含求解器（零文字溢出）+ 标准 Web 基线 JPG 导出。
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

EXTRA_ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置/特别番外篇"
RAW_DIR = os.path.join(EXTRA_ROOT, "panels")
CLEAN_DIR = os.path.join(EXTRA_ROOT, "export_ready_1080x1620")
OUT_DIR = os.path.join(EXTRA_ROOT, "export_with_bubbles_1080x1620")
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


def draw_narration_box(overlay, lines, x, y, font_size=31, pad_x=24, pad_y=18, anchor="tl"):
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


def draw_pov_dialogue_box(overlay, lines, cx, cy, font_size=31, pad_x=28, pad_y=20):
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


def draw_speech_bubble(overlay, lines, cx, cy, tail_target=None, font_size=28, pad_x=56, pad_y=30):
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
            [scx - rx + shrink, scy - ry + shrink, scx + rx - shrink, scy + ry - shrink],
            fill=fill_col,
        )
    else:
        draw.ellipse(bbox, fill=fill_col, outline=outline_col, width=border_w)

    draw_centered_lines(draw, lines, font, scx, scy - th / 2, gap)


def render_page(raw_filename, out_filename, commands):
    src = os.path.join(RAW_DIR, raw_filename)
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    im.save(os.path.join(CLEAN_DIR, out_filename), format="JPEG", quality=92, optimize=True, subsampling=2)

    base = im.convert("RGBA")
    overlay = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))

    for cmd in commands:
        kind = cmd[0]
        if kind == "narr":
            _, lines, x, y, kw = cmd
            draw_narration_box(overlay, lines, x, y, **kw)
        elif kind == "bubble":
            _, lines, cx, cy, tail, kw = cmd
            draw_speech_bubble(overlay, lines, cx, cy, tail_target=tail, **kw)
        elif kind == "pov":
            _, lines, cx, cy, kw = cmd
            draw_pov_dialogue_box(overlay, lines, cx, cy, **kw)

    overlay_small = overlay.resize((W, H), Image.LANCZOS)
    out = Image.alpha_composite(base, overlay_small).convert("RGB")
    out.save(os.path.join(OUT_DIR, out_filename), format="JPEG", quality=92, optimize=True, subsampling=2)


PAGES = [
    ("EX_01_morning_wakeup_twins.png", "01_morning_wakeup_twins.jpg", [
        ("narr", ["几年后的九天云端仙府，桃花又开了一季。", "清晨刚睁眼，总有一冷一热两只小团子守在榻前。"], 540, 22, {"anchor": "tc", "font_size": 29}),
        ("bubble", ["爹爹快起床啦！", "说好今天带我们出去玩的！"], 775, 255, (735, 455), {"font_size": 26, "pad_x": 46, "pad_y": 26}),
        ("bubble", ["爹爹，巳时快到了。", "再不起，娘亲烙的饼要凉了。"], 270, 325, (285, 500), {"font_size": 25, "pad_x": 44, "pad_y": 26}),
        ("pov", ["哈哈，这就起！咱们小暖小寒一唱一和，", "爹爹哪敢赖床呀。"], 540, 1500, {"font_size": 31}),
    ]),
    ("EX_02_secret_gift_list_courtyard.png", "02_secret_gift_list_courtyard.jpg", [
        ("bubble", ["金黄大圆饼装好啦！", "今天怎么两个小家伙这么积极，", "非要出门逛一整天呀？"], 250, 155, (410, 315), {"font_size": 24, "pad_x": 44, "pad_y": 26}),
        ("bubble", ["嘿嘿，因为今天天气最好嘛！", "爹爹咱们快出发！"], 770, 1485, (815, 1170), {"font_size": 25, "pad_x": 46, "pad_y": 24}),
        ("pov", ["小禾笑着拎起竹篮，全然没发觉——", "身边俩小大人正藏着一桩秘密呢。"], 290, 1515, {"font_size": 25, "pad_x": 20, "pad_y": 14}),
    ]),
    ("EX_03_entering_dragon_palace.png", "03_entering_dragon_palace.jpg", [
        ("narr", ["第一站，东海之底。", "你笑着抬袖一分，澄澈碧波化作晶莹水穹护住一家四口。"], 540, 22, {"anchor": "tc", "font_size": 29}),
        ("bubble", ["哇——！爹爹你看，", "鱼儿在咱们头顶上飞呀！"], 275, 1345, (325, 1085), {"font_size": 26, "pad_x": 44, "pad_y": 24}),
        ("pov", ["抓紧爹爹的袖子，", "前头水晶龙宫更漂亮呢。"], 300, 1525, {"font_size": 29}),
    ]),
    ("EX_04_dragon_king_pearls.png", "04_dragon_king_pearls.jpg", [
        ("bubble", ["两位小仙姑驾到，老龙有失远迎！", "这几筐南海明珠，", "拿去当弹珠滚着玩可好？"], 315, 160, (355, 455), {"font_size": 24, "pad_x": 46, "pad_y": 26}),
        ("bubble", ["阿凡哥你看寒儿，", "眼睛都笑弯啦！"], 810, 210, (730, 445), {"font_size": 25, "pad_x": 44, "pad_y": 24}),
        ("bubble", ["谢谢龙爷爷！爹爹你看，这个比石子还会发光呢！"], 540, 1525, (595, 1280), {"font_size": 26, "pad_x": 50, "pad_y": 22}),
    ]),
    ("EX_05_warm_jade_pearl.png", "05_warm_jade_pearl.jpg", [
        ("bubble", ["太大了娘亲拿着沉。", "就这颗，晚上放床头暖手刚好。"], 275, 115, (350, 355), {"font_size": 23, "pad_x": 38, "pad_y": 22}),
        ("bubble", ["姐你真细心！", "第一样到手，嘘——别让娘亲发现！"], 775, 255, (720, 415), {"font_size": 23, "pad_x": 38, "pad_y": 22}),
        ("pov", ["（这两个小鬼头，背着娘亲悄悄攒什么宝贝呢……）"], 540, 1545, {"font_size": 28, "pad_y": 16}),
    ]),
    ("EX_06_new_heavenly_court.png", "06_new_heavenly_court.jpg", [
        ("narr", ["第二站，九重天新司命阁。", "昔日冰冷天门已拆，只余问心灯照亮众生同行的长桥。"], 540, 22, {"anchor": "tc", "font_size": 29}),
        ("bubble", ["阿凡哥你看，那些凡人乡亲们……", "真的能自己笑着走过长桥呢。"], 305, 255, (255, 620), {"font_size": 25, "pad_x": 46, "pad_y": 24}),
        ("pov", ["嗯，旧规矩改了，天上自然也就暖和了。", "以后你随时想来散步都行。"], 725, 1485, {"font_size": 28}),
    ]),
    ("EX_07_white_immortal_beard_pull.png", "07_white_immortal_beard_pull.jpg", [
        ("bubble", ["哎哟小祖宗轻点扯……", "老朽这有新收的桂花糖，先吃糖啊！"], 275, 115, (465, 360), {"font_size": 24, "pad_x": 42, "pad_y": 22}),
        ("bubble", ["白胡子爷爷！", "你的胡子比云彩还软乎呀！"], 810, 240, (805, 610), {"font_size": 24, "pad_x": 42, "pad_y": 22}),
        ("bubble", ["爷爷，玉简我按号排好了。还有，你胡子歪了。"], 540, 1530, (285, 1180), {"font_size": 26, "pad_x": 50, "pad_y": 22}),
    ]),
    ("EX_08_heavenly_seal_contract.png", "08_heavenly_seal_contract.jpg", [
        ("bubble", ["爷爷，爹爹说你的印章最管用。", "请帮我们盖一个，不许赖账。"], 295, 175, (260, 485), {"font_size": 25, "pad_x": 46, "pad_y": 26}),
        ("bubble", ["……好！老朽便是拼了道行，", "也定给二位小仙姑盖得端端正正！"], 745, 1340, (760, 740), {"font_size": 25, "pad_x": 46, "pad_y": 24}),
        ("pov", ["（《一家四口永远不许分开契》……俩小丫头真让人心化了。）"], 540, 1535, {"font_size": 27, "pad_y": 16}),
    ]),
    ("EX_09_star_lantern_observatory.png", "09_star_lantern_observatory.jpg", [
        ("narr", ["司星观灯台前，万千灵鹤衔着人间愿火起落——天上星河与凡尘灯火再无隔绝。"], 540, 20, {"anchor": "tc", "font_size": 26, "pad_y": 14}),
        ("bubble", ["爹爹，下面亮灯的地方，", "就是咱们待会儿要去的灯会吗？"], 275, 865, (295, 1060), {"font_size": 24, "pad_x": 42, "pad_y": 24}),
        ("pov", ["嗯，抓紧爹爹的袖子，咱们先回一趟后山，再去逛灯会！"], 540, 1535, {"font_size": 28, "pad_y": 16}),
    ]),
    ("EX_10_revisiting_star_spring.png", "10_revisiting_star_spring.jpg", [
        ("narr", ["第三站，故村后山。当年你四五岁独行入雾的星泉，今日为四五岁的女儿再度重现。"], 540, 20, {"anchor": "tc", "font_size": 26, "pad_y": 14}),
        ("bubble", ["阿凡哥，这儿就是你小时候", "独自坐了十年的星泉呀……"], 285, 295, (295, 515), {"font_size": 25, "pad_x": 44, "pad_y": 24}),
        ("pov", ["当年一个人看星，如今领着你和暖儿寒儿一起，才算圆满。"], 540, 1535, {"font_size": 28, "pad_y": 16}),
    ]),
    ("EX_11_twins_at_star_spring.png", "11_twins_at_star_spring.jpg", [
        ("bubble", ["哈哈哈哈！爹爹你看，", "我把天上的星星捞起来啦！"], 790, 275, (810, 680), {"font_size": 25, "pad_x": 44, "pad_y": 24}),
        ("bubble", ["别溅湿娘亲衣裳。", "……爹爹当年在这儿，一定很安静吧。"], 325, 1385, (285, 1085), {"font_size": 23, "pad_x": 42, "pad_y": 22}),
        ("pov", ["以前是挺安静的——不过现在听见你们叽叽喳喳，更像仙境。"], 540, 1545, {"font_size": 27, "pad_y": 14}),
    ]),
    ("EX_12_lotus_leaf_buns_callback.png", "12_lotus_leaf_buns_callback.jpg", [
        ("bubble", ["快趁热吃！当年你四五岁下山，", "我也是站在这路口拿荷叶包子等你的。"], 290, 95, (445, 275), {"font_size": 24, "pad_x": 42, "pad_y": 20}),
        ("bubble", ["爹爹吃我这个，最烫最香。"], 265, 1340, (265, 1080), {"font_size": 25, "pad_x": 44, "pad_y": 20}),
        ("pov", ["当年等包子的小姑娘，如今带着两个", "小姑娘一起等我了。"], 335, 1515, {"font_size": 27, "pad_y": 16}),
    ]),
    ("EX_13_mortal_lantern_festival.png", "13_mortal_lantern_festival.jpg", [
        ("narr", ["华灯初上，一家四口敛去仙光步入人间上元长街——笑语盈盈，宛如寻常人家。"], 540, 20, {"anchor": "tc", "font_size": 26, "pad_y": 14}),
        ("bubble", ["爹爹高高！我要看走马灯，", "还要再吃一串糖葫芦！"], 325, 425, (615, 395), {"font_size": 25, "pad_x": 44, "pad_y": 24}),
        ("pov", ["坐稳啦小火苗！前面你娘亲和暖儿正回头笑咱们呢。"], 540, 1535, {"font_size": 28, "pad_y": 16}),
    ]),
    ("EX_14_xiaohe_wonders_quiet_nuan.png", "14_xiaohe_wonders_quiet_nuan.jpg", [
        ("bubble", ["阿凡哥……寒儿都玩疯了，", "可暖儿逛了一天都绷着小脸没怎么笑，", "是不是累着啦？"], 315, 170, (545, 365), {"font_size": 24, "pad_x": 46, "pad_y": 26}),
        ("pov", ["别急，再等一息——咱们家冷静小管家，正憋着大招呢。"], 540, 1530, {"font_size": 28, "pad_y": 18}),
    ]),
    ("EX_15_birthday_surprise_nuan_smile.png", "15_birthday_surprise_nuan_smile.jpg", [
        ("bubble", ["傻丫头……你们俩偷偷忙活一整天，", "原来是为了娘亲生辰呀……"], 255, 102, (420, 275), {"font_size": 23, "pad_x": 38, "pad_y": 20}),
        ("bubble", ["娘亲生辰快乐！！", "爹爹也快来看呀！"], 825, 445, (765, 650), {"font_size": 25, "pad_x": 44, "pad_y": 24}),
        ("bubble", ["今天忙着攒礼物没顾上笑……现在礼成啦。", "娘亲和爹爹以后每天都要像今天一样暖暖的！"], 540, 1495, (320, 1190), {"font_size": 26, "pad_x": 52, "pad_y": 26}),
    ]),
    ("EX_16_extra_finale_family_home.png", "16_extra_finale_family_home.jpg", [
        ("bubble", ["阿凡哥，以前总觉得神仙日子远在天边……", "如今才明白，有你和暖儿寒儿在的地方，才是真正的仙境。"], 540, 86, (540, 245), {"font_size": 24, "pad_x": 48, "pad_y": 20}),
        ("pov", ["嗯，往后岁岁年年，", "咱们一家四口慢慢逛遍三界。"], 325, 1385, {"font_size": 28, "pad_y": 16}),
        ("narr", ["从一念破局，到四口圆满。三界长明，人间烟火永不熄。"], 540, 1578, {"anchor": "bc", "font_size": 29, "pad_y": 14}),
    ]),
]


def main():
    for raw_fn, out_fn, cmds in PAGES:
        render_page(raw_fn, out_fn, cmds)
    print(f"Exported {len(PAGES)} clean JPGs + rendered {len(PAGES)} comic-bubble JPGs for Extra Episode (0 overflows)!")

    # Build 2 QA contact sheets (8 panels each, 4x2)
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".jpg"))
    for idx, chunk in enumerate([files[:8], files[8:]], 1):
        cw, ch = 360, 540
        sheet = Image.new("RGB", (cw * 4, ch * 2), (24, 24, 24))
        for i, fn in enumerate(chunk):
            im = Image.open(os.path.join(OUT_DIR, fn)).resize((cw, ch), Image.LANCZOS)
            r, c = divmod(i, 4)
            sheet.paste(im, (c * cw, r * ch))
        out_qa = f"/tmp/extra_qa_{idx}.jpg"
        sheet.save(out_qa, quality=88)
        print("Built", out_qa)


if __name__ == "__main__":
    main()
