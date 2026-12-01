#!/usr/bin/env python3
"""
《爽！——仙凡有别，这一次我来制作真结局！》第二话（云端仙府 · 凤冠大婚与重塑仙规）
漫画对话框与台词自动排版合成工具（27 页电影级零断层完全版 + 27 页无字纯净原画版）
采用精确椭圆包含求解器（零文字溢出）+ 标准 Web 基线 JPG 导出。
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

EP2_ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置/第二话"
RAW_DIR = os.path.join(EP2_ROOT, "panels")
CLEAN_DIR = os.path.join(EP2_ROOT, "export_ready_1080x1620")
OUT_DIR = os.path.join(EP2_ROOT, "export_with_bubbles_1080x1620")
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


def draw_speech_bubble(overlay, lines, cx, cy, tail_target=None, font_size=31, pad_x=64, pad_y=38):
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
    ("E2_01_choosing_home_in_clouds.png", "01_choosing_home_in_clouds.jpg", [
        ("pov", ["小禾，以后咱们就在天上安个家吧。", "你想要一座什么样的房子？"], 540, 125, {"font_size": 32}),
        ("bubble", ["只要有阿凡哥在身边，", "哪怕还是村里那间小茅草屋，", "我也觉得很好呀。"], 540, 1435, (520, 1185), {"font_size": 30, "pad_x": 62, "pad_y": 36}),
    ]),
    ("E2_02_conjuring_cloud_palace.png", "02_conjuring_cloud_palace.jpg", [
        ("narr", ["你笑着摇头，宽袖迎着漫天霞光轻轻一拂——", "翻涌的云海间，清光勾勒出飞檐玉桥、苍松流瀑。"], 540, 26, {"anchor": "tc", "font_size": 31}),
        ("pov", ["茅草屋风吹雨淋的，可配不上你。", "既然成了神仙，那便住得像样些。"], 370, 1475, {"font_size": 32}),
    ]),
    ("E2_03_cloud_palace_panoramic.png", "03_cloud_palace_panoramic.jpg", [
        ("narr", ["不过一念之间，一座清雅绝尘、", "比旧仙门气派十倍的九天大仙府，", "便稳稳落在了云端之上。"], 28, 28, {"anchor": "tl", "font_size": 32}),
        ("narr", ["仙鹤绕松，玉瀑垂云。", "往后岁岁年年，再不会有屋朽墙倾、风吹雨淋。"], 540, 1580, {"anchor": "bc", "font_size": 32}),
    ]),
    ("E2_04_palace_veranda_flatbread.png", "04_palace_veranda_flatbread.jpg", [
        ("bubble", ["阿凡哥，快尝尝！", "用仙府泉水烙的大圆饼，", "好像比从前还香呢！"], 260, 140, (440, 385), {"font_size": 25, "pad_x": 46, "pad_y": 28}),
        ("pov", ["嗯，天上地下的山珍海味，", "都比不上你烙的这一口。"], 540, 1485, {"font_size": 33}),
    ]),
    ("E2_04b_dusk_veranda_wedding_thought.png", "04b_dusk_veranda_wedding_thought.jpg", [
        ("narr", ["暮色染透花廊，看着她端起碗碟温柔回眸的模样，", "你心中忽然泛起一股安稳而笃定的暖意。"], 540, 22, {"anchor": "tc", "font_size": 29, "pad_y": 16}),
        ("pov", ["新家既已安好，十几年相伴总不能让她无名无分——", "当年村口没能许她的那场风光大婚，该由我亲手补齐。"], 540, 1500, {"font_size": 28, "pad_x": 26, "pad_y": 16}),
    ]),
    ("E2_05_starlit_wedding_prep.png", "05_starlit_wedding_prep.jpg", [
        ("narr", ["夜幕降临，你趁她歇息时独自立上玉桥高处，并指轻点星河。"], 540, 26, {"anchor": "tc", "font_size": 30}),
        ("narr", ["红绸绕玉栏，万灯入星海。", "今夜这漫天星灯桃花，皆是为向她求亲所备。"], 540, 1578, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E2_05b_proposal_phoenix_hairpin.png", "05b_proposal_phoenix_hairpin.jpg", [
        ("pov", ["村口那年没来得及正式问你——", "小禾，你愿意明媒正娶，嫁给我吗？"], 540, 118, {"font_size": 30, "pad_y": 16}),
        ("bubble", ["……我愿意！", "阿凡哥，我等这一天等了好久好久。"], 345, 1465, (425, 1280), {"font_size": 26, "pad_x": 48, "pad_y": 26}),
    ]),
    ("E2_05c_crimson_clouds_shock_sects.png", "05c_crimson_clouds_shock_sects.jpg", [
        ("narr", ["她含笑应允的刹那，大道感应你心意欢喜——", "九天苍穹自发垂落万里绯红瑞霞，仙鹤衔花清唳，传遍九州云海！"], 540, 22, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 15}),
        ("bubble", ["天降赤霞、仙鹤衔花……那位前辈竟要定下大婚吉时了！", "快！速搬宗门重宝，随老夫连夜赴仙府桥外恭贺！"], 540, 1465, (535, 1300), {"font_size": 25, "pad_x": 54, "pad_y": 26}),
    ]),
    ("E2_06_sect_elders_offering_gifts.png", "06_sect_elders_offering_gifts.jpg", [
        ("narr", ["转眼便是大婚吉夜，云雾氤氲的仙府玉桥外早早排起了贺喜长队——", "昔日高高在上的白发仙人与各宗老祖，此刻皆捧着重礼躬身门外。"], 540, 24, {"anchor": "tc", "font_size": 28, "pad_x": 22, "pad_y": 16}),
        ("bubble", ["恭贺前辈与仙子百年好合！", "薄礼已置桥外，晚辈等不敢惊扰大婚，", "这便告退！"], 540, 1425, (540, 1165), {"font_size": 28, "pad_x": 62, "pad_y": 36}),
    ]),
    ("E2_06b_red_silk_crane_procession.png", "06b_red_silk_crane_procession.jpg", [
        ("narr", ["十里红绸铺玉桥，百鹤衔花引路——", "万盏仙灯齐明，星海云霞皆作仪仗。"], 540, 22, {"anchor": "tc", "font_size": 29, "pad_y": 16}),
        ("pov", ["红妆十里，花雨满天——今晚，你是九天最美的新娘。"], 540, 1550, {"font_size": 28, "pad_y": 14}),
    ]),
    ("E2_06c_bowing_under_starlit_heaven.png", "06c_bowing_under_starlit_heaven.jpg", [
        ("narr", ["无需任何旧仙门长老主婚——只以九天星河为证，红绸牵巾，夫妻对拜！"], 540, 20, {"anchor": "tc", "font_size": 27, "pad_y": 14}),
        ("pov", ["一拜星河为证，二拜夫妻同心——", "从此执手，再不相负。"], 345, 1495, {"font_size": 29, "pad_y": 16}),
    ]),
    ("E2_07_entering_bridal_chamber.png", "07_entering_bridal_chamber.jpg", [
        ("narr", ["礼成之后，你推开那扇红烛摇曳、星河满窗的新房木门。"], 540, 26, {"anchor": "tc", "font_size": 31}),
        ("narr", ["绛红绣金纱幔之间，她安安静静坐在那里——", "不是虚无缥缈的幻梦，而是触手可及的真切人间。"], 540, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E2_08_lifting_real_red_veil.png", "08_lifting_real_red_veil.jpg", [
        ("bubble", ["阿凡哥……"], 195, 138, (370, 390), {"font_size": 34, "pad_x": 54, "pad_y": 28}),
        ("pov", ["小禾，往后千秋万岁，", "再没什么能把我们分开了。"], 540, 1490, {"font_size": 34}),
    ]),
    ("E2_09_drinking_nuptial_wine.png", "09_drinking_nuptial_wine.jpg", [
        ("bubble", ["阿凡哥……", "我不是在做梦吧？"], 540, 130, (540, 330), {"font_size": 30, "pad_x": 56, "pad_y": 28}),
        ("pov", ["不是梦。", "从今往后，每一天都是真的。"], 340, 1485, {"font_size": 33}),
    ]),
    ("E2_09b_wedding_night_starry_window.png", "09b_wedding_night_starry_window.jpg", [
        ("narr", ["褪去沉重凤冠，推开星河满窗的雕花木扇。", "灯影摇曳间，大婚之夜的晚风都透着安稳甜意。"], 540, 22, {"anchor": "tc", "font_size": 29, "pad_y": 16}),
        ("bubble", ["阿凡哥，今晚的星星真亮呀……", "往后每天醒来，咱们都能这样并肩看云吗？"], 540, 1480, (540, 1300), {"font_size": 26, "pad_x": 52, "pad_y": 26}),
    ]),
    ("E2_10_looking_down_at_mortal_storm.png", "10_looking_down_at_mortal_storm.jpg", [
        ("narr", ["新婚翌日清晨，云海裂开一道缝隙。", "下方人间大地正逢大旱灾劫，黑烟四起。"], 540, 24, {"anchor": "tc", "font_size": 30}),
        ("bubble", ["阿凡哥……下头那片村子，", "好像遭了大灾……他们好可怜呀。"], 665, 1345, (425, 1110), {"font_size": 26, "pad_x": 50, "pad_y": 26}),
        ("narr", ["你眉峰微敛，正欲抬袖相助——九重天云端却骤然降下一道刺目金旨。"], 540, 1582, {"anchor": "bc", "font_size": 27, "pad_y": 14}),
    ]),
    ("E2_11_upper_realm_officials.png", "11_upper_realm_officials.jpg", [
        ("narr", ["原是旧仙门遭裂加之昨夜九天赤霞惊动司命殿——", "三名上界仙官携问罪法旨连夜赶至，见你欲救人间，当即冷声喝止。"], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 15}),
        ("bubble", ["大胆狂徒！私点无灵根凡女成仙已是大逆不道，", "竟还敢妄图插手人间灾劫？！", "凡人生死如草芥，皆乃天条定数，岂容擅改！"], 540, 1415, (540, 1105), {"font_size": 26, "pad_x": 60, "pad_y": 36}),
    ]),
    ("E2_12_reviving_mortal_world.png", "12_reviving_mortal_world.jpg", [
        ("narr", ["你连看都没看那卷金旨一眼，只对着下方人间温润拂袖——", "翠金太初生机如春雨倾泻，枯木抽芽，无辜凡人重续生机！"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("pov", ["天条不救，我来救。", "不过抬手之间，何必看你们脸色？"], 385, 1485, {"font_size": 32}),
    ]),
    ("E2_12b_golden_edict_burns_officials_flee.png", "12b_golden_edict_burns_officials_flee.jpg", [
        ("narr", ["太初清光余韵微荡，那卷冰冷金旨竟在半空寸寸燃作光灰。", "三名上界仙官骇然失色，仓皇驾云逃回九重天宫搬救兵！"], 540, 22, {"anchor": "tc", "font_size": 28, "pad_x": 20, "pad_y": 15}),
        ("pov", ["跑得倒快。既然这帮仙官躲回了天宫——", "走吧，正好顺路上去把账算清。"], 540, 1495, {"font_size": 30, "pad_x": 28, "pad_y": 18}),
    ]),
    ("E2_13_ascending_heavenly_palace.png", "13_ascending_heavenly_palace.jpg", [
        ("bubble", ["阿凡哥，咱们这回", "是要上天宫逛一逛啦？"], 805, 920, (615, 765), {"font_size": 27, "pad_x": 52, "pad_y": 32}),
        ("pov", ["嗯，既然上面总拿老天条说事，", "咱们干脆上去把规矩重新写一遍。"], 385, 1485, {"font_size": 31}),
    ]),
    ("E2_14_walking_past_frozen_guards.png", "14_walking_past_frozen_guards.jpg", [
        ("narr", ["天宫白玉长廊上，金甲天兵列阵如林、神戟齐指。", "你陪着小禾闲庭信步走过——"], 540, 24, {"anchor": "tc", "font_size": 31}),
        ("narr", ["脚下清光微漾，所有锋芒轻飘飘定在半空，", "竟无一人能近身三步。"], 540, 1580, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E2_15_ancient_heavenly_stele.png", "15_ancient_heavenly_stele.jpg", [
        ("narr", ["司命殿正中，矗立着锁满冰冷金链的万载玄玉天碑，", "其上镇压着世间一切“灵根定命、仙凡殊途”的旧铁律。"], 540, 24, {"anchor": "tc", "font_size": 29}),
        ("bubble", ["住手！此乃维系三界万载秩序的太古天碑，", "若是毁了它，天道必崩啊！！"], 540, 1455, (540, 1280), {"font_size": 28, "pad_x": 60, "pad_y": 34}),
    ]),
    ("E2_16_wiping_heavenly_stele.png", "16_wiping_heavenly_stele.jpg", [
        ("narr", ["你笑着隔空轻轻一拂——", "束缚众生的金链化作漫天光蝶，万年腐朽天条消融成明镜玉碑！"], 540, 24, {"anchor": "tc", "font_size": 29, "pad_x": 22, "pad_y": 16}),
        ("pov", ["从今日起，不看出身灵根，不讲仙凡尊卑。", "凡尘有真心善念者，皆可问长生。"], 385, 1480, {"font_size": 31}),
    ]),
    ("E2_17_new_dao_blesses_mortal_world.png", "17_new_dao_blesses_mortal_world.jpg", [
        ("narr", ["旧碑抹平的刹那，万道温润星辉自九重天垂落人间山河。"], 540, 26, {"anchor": "tc", "font_size": 31}),
        ("narr", ["一个不再以灵根画地为牢、不再视凡人如蝼蚁的新神仙时代，", "自此开启。"], 540, 1580, {"anchor": "bc", "font_size": 30}),
    ]),
    ("E2_18_leaving_humbled_heaven.png", "18_leaving_humbled_heaven.jpg", [
        ("narr", ["亲见旧碑抹平后天道未崩反降祥瑞，满殿众仙彻底心服口服、伏地敬拜。", "你却连多留片刻的兴致都没有，只牵着小禾悠然转身。"], 540, 22, {"anchor": "tc", "font_size": 27, "pad_x": 20, "pad_y": 15}),
        ("bubble", ["嘻嘻……阿凡哥，满殿神仙都跪着不说话，", "怪不自在的。咱们回家吧？"], 385, 1465, (435, 1295), {"font_size": 25, "pad_x": 58, "pad_y": 28}),
    ]),
    ("E2_19_returning_to_cloud_palace_sunset.png", "19_returning_to_cloud_palace_sunset.jpg", [
        ("narr", ["办完惊动三界的大事，于你而言，不过像出门散了一趟步。"], 540, 26, {"anchor": "tc", "font_size": 31}),
        ("narr", ["归来时夕阳正好，云端仙府的桃花与暖灯，", "正静静等着主人回家。"], 540, 1578, {"anchor": "bc", "font_size": 31}),
    ]),
    ("E2_20_finale_tea_in_cloud_palace.png", "20_finale_tea_in_cloud_palace.jpg", [
        ("bubble", ["阿凡哥，茶沏好啦。", "明天去看东海日出，还是在院里看桃花呀？"], 540, 80, None, {"font_size": 26, "pad_x": 58, "pad_y": 18}),
        ("pov", ["时间多的是。咱们慢慢看，看一辈子。"], 540, 1500, {"font_size": 34, "pad_y": 20}),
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

    print(f"Exported {len(PANELS_SPEC)} clean JPGs + rendered {len(PANELS_SPEC)} comic-bubble JPGs for Episode 2 (0 overflows)!")


def build_qa_sheets():
    tw, th = 360, 540
    for idx, sl in enumerate([(0, 12), (12, 24), (24, 27)], start=1):
        chunk = PANELS_SPEC[sl[0]:sl[1]]
        rows = math.ceil(len(chunk) / 4)
        sheet = Image.new("RGB", (tw * 4, th * rows), (24, 24, 28))
        for i, (_, out_name, _) in enumerate(chunk):
            im = Image.open(os.path.join(OUT_DIR, out_name)).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((i % 4) * tw, (i // 4) * th))
        sheet.save(f"/tmp/ep2_fixed_qa_{idx}.jpg", "JPEG", quality=92)
    print("Built /tmp/ep2_fixed_qa_1..3.jpg")


if __name__ == "__main__":
    export_clean_and_render()
    build_qa_sheets()
