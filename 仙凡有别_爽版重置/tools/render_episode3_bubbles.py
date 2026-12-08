#!/usr/bin/env python3
"""
《爽！——仙凡有别，这一次我来制作真结局！》第三话（东海日出 · 拔除三世祸根 · 重返故村 · 三部曲大结局）
24 页电影级完全版漫画对话框与台词自动排版合成工具（24 页带字成片 + 24 页无字纯净原画）
采用精确椭圆包含求解器（零文字溢出）+ 2x 超采样抗锯齿 + 标准 Web 基线 JPG 导出。
"""

import os
import glob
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
        ("narr", ["翌日清晨，霞光初透云海。", "你牵起小禾的手，正准备兑现昨晚在花廊下的约定。"], 28, 28, {"anchor": "tl", "font_size": 30}),
        ("bubble", ["阿凡哥，快走呀！", "听说东海的日出可亮啦，", "去晚了太阳公公就要爬高啦！"], 345, 1425, (530, 1185), {"font_size": 28, "pad_x": 62, "pad_y": 36}),
    ]),
    ("E3_02_dragon_king_welcoming.png", "02_dragon_king_welcoming.jpg", [
        ("narr", ["刚踏入东海云空，碧波骤然分作两道——", "老东海龙王竟率满宫水族诚惶诚恐捧着珍果明珠伏海迎驾。"], 540, 24, {"anchor": "tc", "font_size": 29}),
        ("bubble", ["小龙不知尊上与仙子大驾光临！", "已备下东海仙果灵茶与百斛明珠，恭请二位入水晶宫一叙！"], 540, 1340, (540, 1150), {"font_size": 26, "pad_x": 62, "pad_y": 34}),
        ("pov", ["茶果留下，你们退下罢。今天只陪她清清净净看场日出。"], 540, 1525, {"font_size": 30, "pad_y": 18}),
    ]),
    ("E3_03_east_sea_sunrise_together.png", "03_east_sea_sunrise_together.jpg", [
        ("narr", ["遣散了浩荡龙宫仪仗，你们并肩坐在云海环绕的青石海礁上，", "静静看着一轮淡金朝阳跃出海面。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥你看，海面都在发光呢！", "比我梦里见过的还要好看百倍！"], 345, 1345, (560, 1150), {"font_size": 28, "pad_x": 60, "pad_y": 34}),
        ("pov", ["慢慢看。今天一整日的光景，都只归咱们俩。"], 380, 1525, {"font_size": 30, "pad_y": 18}),
    ]),
    ("E3_03b_sunrise_breakfast_hair_tuck.png", "04_sunrise_breakfast_hair_tuck.jpg", [
        ("narr", ["朝阳铺金，你顺手将海风吹乱的鬓发轻轻拢到她耳后；", "身旁漆盘里摆着龙王送来的清甜仙果与桂花茶点。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["嘻嘻，这仙果甜丝丝的，", "比桂花糕还香呢！阿凡哥快尝一口！"], 330, 1345, (480, 1130), {"font_size": 27, "pad_x": 60, "pad_y": 34}),
        ("pov", ["慢点吃，海风大，别沾着头发。"], 345, 1530, {"font_size": 30, "pad_y": 18}),
    ]),
    ("E3_03c_wading_golden_waves_playful.png", "05_wading_golden_waves_playful.jpg", [
        ("narr", ["吃完早点，她索性脱了鞋袜、提着裙角踩进温热金浪里，", "顽皮地朝你扬起一脚碎金浪花。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥接招！", "看你这身仙袍接不接得住", "东海的浪花！"], 245, 455, (430, 345), {"font_size": 26, "pad_x": 54, "pad_y": 34}),
        ("pov", ["好啊，泼湿了衣裳，", "待会儿可不许赖账。"], 815, 1020, {"font_size": 28, "pad_x": 26, "pad_y": 16}),
    ]),
    ("E3_04a_kunlun_catching_snowflakes.png", "06_kunlun_catching_snowflakes.jpg", [
        ("narr", ["午后乘云西去，转眼踏入千里冰封的昆仑雪巅。", "寒风距你们三尺便融作暖春微风，她却偏要伸手去接雪。"], 28, 24, {"anchor": "tl", "font_size": 28, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["咦？外头下这么大雪，", "站在你身旁居然", "一点都不冷！"], 265, 435, (485, 445), {"font_size": 26, "pad_x": 54, "pad_y": 32}),
        ("pov", ["冷了可别冻着小手。走，前面还有暖玉瑶池。"], 330, 1525, {"font_size": 29, "pad_y": 18}),
    ]),
    ("E3_04_kunlun_snow_lotus_hairpin.png", "07_kunlun_snow_lotus_hairpin.jpg", [
        ("pov", ["这昆仑雪莲清清凉凉的，配你正好。"], 540, 108, {"font_size": 32, "pad_y": 18}),
        ("bubble", ["嘿嘿……那我可要戴一辈子，", "绝对不摘下来！"], 385, 1465, (505, 1210), {"font_size": 29, "pad_x": 60, "pad_y": 32}),
    ]),
    ("E3_04b_jade_spring_reflection.png", "08_jade_spring_reflection.jpg", [
        ("narr", ["漫天细雪落进碧玉温泉化作点点微光。", "她趴在暖玉池畔，对着清澈水影照个不停。"], 28, 24, {"anchor": "tl", "font_size": 28, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥你看水里的倒影，", "这雪莲是不是衬得我", "又好看两分呀？"], 245, 690, (430, 515), {"font_size": 26, "pad_x": 54, "pad_y": 34}),
        ("pov", ["本来就好看，不差这一朵花。"], 265, 955, {"font_size": 28, "pad_y": 16}),
    ]),
    ("E3_05_thinking_of_home_village.png", "09_thinking_of_home_village.jpg", [
        ("narr", ["踏云归途经过熟悉的青翠山谷，小禾望着云下袅袅炊烟，眼底泛起温柔怀念。"], 540, 14, {"anchor": "tc", "font_size": 26, "pad_x": 18, "pad_y": 11}),
        ("bubble", ["阿凡哥……咱们许久没回老村子看看啦。", "顺路下去逛一逛，好不好？"], 540, 1345, (540, 1170), {"font_size": 28, "pad_x": 62, "pad_y": 34}),
        ("pov", ["好。你在云上看两眼风景，咱们这就回家看看。"], 540, 1525, {"font_size": 30, "pad_y": 18}),
    ]),
    ("E3_05b_eradicating_blood_sect_root.png", "10_eradicating_blood_sect_root.jpg", [
        ("narr", ["落云之前，你垂眸扫过万里河山——", "千里外深山中，曾派出邪修残害凡俗的血煞魔窟正暗聚血阵。"], 540, 24, {"anchor": "tc", "font_size": 29}),
        ("narr", ["指尖一缕清光破空直落，魔窟连根带脉", "无声化作净莲清泉，人间自此永绝此患。"], 540, 1580, {"anchor": "bc", "font_size": 30}),
    ]),
    ("E3_05c_burning_sever_kinship_edicts.png", "11_burning_sever_kinship_edicts.jpg", [
        ("narr", ["广袖轻拂，春风越过下界万宗——压在凡俗灵苗头顶的", "‘入宗断亲’旧铁碑裂开绽满桃枝，百年强拘名册自燃化蝶。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("narr", ["从此修道再不必生离死别。", "旧仙门白发仙人仰望花开，彻底释怀，拱手归顺新道。"], 540, 1580, {"anchor": "bc", "font_size": 30}),
    ]),
    ("E3_05d_blessing_village_earth_vein.png", "12_blessing_village_earth_vein.jpg", [
        ("narr", ["目光落回自家故土，地脉枯瘠处", "仍隐隐伏着一丝早衰病苦的旧命刻痕。"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("narr", ["一缕太初春意无声落入山谷——荒坡生泉开花、", "破屋化青瓦，整座村子的命数就此彻底改写。"], 28, 1580, {"anchor": "bl", "font_size": 29}),
    ]),
    ("E3_06_village_reborn_paradise.png", "13_village_reborn_paradise.jpg", [
        ("narr", ["等到你们真正踏落村口时，青石铺路、桃花满枝；", "茅草陋室化作整洁瓦房，稻浪翻金，风调雨顺。"], 540, 26, {"anchor": "tc", "font_size": 30}),
        ("narr", ["新天规落了春雨，山河也跟着换了新颜。", "小禾看着焕然一新的故土，欢喜得眉眼弯弯。"], 540, 1580, {"anchor": "bc", "font_size": 30}),
    ]),
    ("E3_07_xiaohe_happy_watching_villagers.png", "14_xiaohe_happy_watching_villagers.jpg", [
        ("narr", ["桃花树下，乡亲们满载丰收而归，孩童在暖阳里追逐彩蝶，", "处处都是安居乐业的好光景。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥你看，连后山的桃花都开得这么旺，", "大家的日子真是越过越红火啦！"], 540, 1345, (520, 1170), {"font_size": 27, "pad_x": 62, "pad_y": 34}),
        ("pov", ["嗯。往后的每一年，都会比今年更好。"], 540, 1525, {"font_size": 30, "pad_y": 18}),
    ]),
    ("E3_08b_granny_healthy_reunion_courtyard.png", "15_granny_healthy_reunion_courtyard.jpg", [
        ("narr", ["步入青砖新院，当年忧心你们生离的白发老奶奶正精神矍铄地迎上前；", "院后竹竿上，晴空下晒着素净青衣。"], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 14}),
        ("bubble", ["哎哟！小禾丫头和阿凡哥回来啦！", "前几夜落了场暖雨，", "老身这把老骨头竟全利索啦！"], 300, 405, (235, 620), {"font_size": 25, "pad_x": 54, "pad_y": 32}),
        ("bubble", ["奶奶您硬朗着呢！我们往后常回来看您！"], 520, 1480, (560, 1210), {"font_size": 28, "pad_x": 58, "pad_y": 26}),
    ]),
    ("E3_09b_back_hill_peach_blossoms_no_grave.png", "16_back_hill_peach_blossoms_no_grave.jpg", [
        ("narr", ["绕到村后山坡——旧命里原本该荒草孤碑的地方，", "如今满山桃花映日，暖泉潺潺，只余野花随风轻摇。"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["阿凡哥，今天的后山暖洋洋的，", "真好闻呀！给你一朵小花！"], 355, 1345, (480, 1140), {"font_size": 28, "pad_x": 58, "pad_y": 32}),
        ("pov", ["真好看，先拿回去插篮子里。"], 420, 1525, {"font_size": 30, "pad_y": 18}),
    ]),
    ("E3_10b_tiger_shoes_blessing_lane.png", "17_tiger_shoes_blessing_lane.jpg", [
        ("narr", ["沿阳光村道往回走，老奶奶笑着从篮里取出一双虎头鞋塞进小禾怀里。"], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 14}),
        ("bubble", ["听闻你们在天上成了亲，", "老身连夜纳了这双虎头鞋，", "讨个添丁纳福的好彩头！"], 270, 315, (235, 535), {"font_size": 25, "pad_x": 52, "pad_y": 32}),
        ("bubble", ["哎呀奶奶，", "这也太早啦……"], 790, 295, (720, 445), {"font_size": 26, "pad_x": 48, "pad_y": 28}),
        ("pov", ["不早，针脚真密。先收好，过几年准用得上。"], 375, 1530, {"font_size": 29, "pad_y": 18}),
    ]),
    ("E3_11b_hot_flatbreads_under_old_tree.png", "18_hot_flatbreads_under_old_tree.jpg", [
        ("narr", ["走到村口老树下那处最初的分岔路口，", "乡邻小娃抱来一篮刚出锅的金黄大圆饼。"], 540, 22, {"anchor": "tc", "font_size": 28, "pad_x": 22, "pad_y": 14}),
        ("bubble", ["阿凡哥、小禾姐！", "俺娘刚烙好的大圆饼，", "叫我送来给你们路上吃！"], 275, 395, (245, 585), {"font_size": 25, "pad_x": 52, "pad_y": 32}),
        ("bubble", ["不用留着路上吃啦——", "阿凡哥张嘴，咱们趁热现在就吃掉！"], 510, 1508, (640, 1280), {"font_size": 26, "pad_x": 56, "pad_y": 24}),
    ]),
    ("E3_12_xiaohe_relieved_smile_sunlight.png", "19_xiaohe_relieved_smile_sunlight.jpg", [
        ("narr", ["春风拂过村口老路，", "暖阳干净透亮，再无半点旧日尘埃。"], 28, 28, {"anchor": "tl", "font_size": 31}),
        ("bubble", ["嗯！往后每次回来，", "都像今天这么开心！"], 345, 1465, (495, 1185), {"font_size": 30, "pad_x": 60, "pad_y": 32}),
    ]),
    ("E3_13_home_courtyard_dinner.png", "20_home_courtyard_dinner.jpg", [
        ("narr", ["傍晚回到修葺一新的老屋小院，", "一桌热气腾腾的家常菜与刚烙的金黄大圆饼香气扑鼻。"], 540, 24, {"anchor": "tc", "font_size": 29}),
        ("bubble", ["不管外面仙府有多大，", "回到自家小院吃口热饭，永远是最踏实的事。"], 540, 1475, None, {"font_size": 27, "pad_x": 64, "pad_y": 32}),
    ]),
    ("E3_14_leaving_village_lantern_night.png", "21_leaving_village_lantern_night.jpg", [
        ("narr", ["夜幕降临，乡亲们点起万家灯火与祈福天灯相送，", "你们携手轻踏晚风重返云海。"], 28, 28, {"anchor": "tl", "font_size": 30}),
        ("narr", ["山河安稳，故土长宁，", "再无一丝牵挂与遗憾。"], 365, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E3_15_moon_boat_starry_river.png", "22_moon_boat_starry_river.jpg", [
        ("bubble", ["阿凡哥，你说咱们这盏灯，", "会飘到哪儿去呀？"], 335, 225, (435, 495), {"font_size": 29, "pad_x": 58, "pad_y": 32}),
        ("pov", ["飘去明天，飘去往后的岁岁年年。"], 375, 1495, {"font_size": 33, "pad_y": 20}),
    ]),
    ("E3_15b_moon_boat_looking_toward_cloud_palace.png", "23_moon_boat_looking_toward_cloud_palace.jpg", [
        ("narr", ["竹篮里妥帖收着老奶奶送的虎头鞋，", "远方云海尽头，", "你们的九天仙府正亮着暖灯迎归。"], 1052, 24, {"anchor": "tr", "font_size": 28, "pad_x": 22, "pad_y": 16}),
        ("pov", ["天上人间都安稳了。往后的好日子，才刚刚开始。"], 540, 1545, {"font_size": 29, "pad_y": 16}),
    ]),
    ("E3_16_trilogy_grand_finale.png", "24_trilogy_grand_finale.jpg", [
        ("bubble", ["阿凡哥，有你在真好呀。"], 540, 86, None, {"font_size": 32, "pad_x": 60, "pad_y": 22}),
        ("narr", ["从村口一念破局，到山河岁月同归——", "这一世，再无痛处，唯有圆满。"], 540, 1578, {"anchor": "bc", "font_size": 31}),
    ]),
]


def export_clean_and_render():
    for folder in (CLEAN_DIR, OUT_DIR):
        for old_f in glob.glob(os.path.join(folder, "*.jpg")):
            os.remove(old_f)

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
    tw, th = 540, 810
    for idx, sl in enumerate([(0, 8), (8, 16), (16, 24)], start=1):
        sheet = Image.new("RGB", (tw * 4, th * 2), (24, 24, 28))
        for i, (_, out_name, _) in enumerate(PANELS_SPEC[sl[0]:sl[1]]):
            im = Image.open(os.path.join(OUT_DIR, out_name)).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((i % 4) * tw, (i // 4) * th))
        sheet.save(f"/tmp/ep3_v2_qa_{idx}.jpg", "JPEG", quality=92)
    print("Built /tmp/ep3_v2_qa_1.jpg, _2.jpg, _3.jpg")


if __name__ == "__main__":
    export_clean_and_render()
    build_qa_sheets()
