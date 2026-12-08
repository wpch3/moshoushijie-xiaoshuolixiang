#!/usr/bin/env python3
"""
构建《爽！——仙凡有别，这一次我来制作真结局！》全三话完整图库与直接下载目录：
  1. 为第一话、第二话、第三话各打包「带对话框成片 ZIP」与「无字纯净原画 ZIP」（共 6 个 ZIP，单包 7–11 MB，点击即下）
  2. 生成分区清晰的 Markdown 图库与直接下载索引：
     - 仙凡有别_爽版重置/全三话完整图库与直接下载目录.md
     - 仙凡有别_爽版重置/README.md（GitHub 进入目录即自动渲染完整图库与下载按钮）
"""

import os
import glob
import zipfile
from urllib.parse import quote

ROOT = "/home/user/moshoushijie-xiaoshuolixiang/仙凡有别_爽版重置"
ZIP_DIR = os.path.join(ROOT, "打包下载_ZIP")
os.makedirs(ZIP_DIR, exist_ok=True)

REPO = "wpch3/moshoushijie-xiaoshuolixiang"
BRANCH = "arena/2df860b2-moshoushijie-xiaoshuolixiang"
BASE_FOLDER = "仙凡有别_爽版重置"


def raw_dl_url(rel_path):
    """GitHub raw URL (triggers direct download for .zip, direct full-res image view/save for .jpg)."""
    full = f"{BASE_FOLDER}/{rel_path}"
    encoded = "/".join(quote(seg, safe="") for seg in full.split("/"))
    return f"https://github.com/{REPO}/raw/{BRANCH}/{encoded}"


def raw_cdn_url(rel_path):
    full = f"{BASE_FOLDER}/{rel_path}"
    encoded = "/".join(quote(seg, safe="") for seg in full.split("/"))
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{encoded}"


def rel_md_path(rel_path):
    return "./" + "/".join(quote(seg, safe="") for seg in rel_path.split("/"))


EPISODES = [
    {
        "key": "ep1",
        "title": "第一话：隐藏选项 D · 破旧仙门",
        "anchor": "ep1",
        "desc": "全 28 页带对话框成片（含 A/B/C → D 破局界面 + 暮色灭邪 → 次日仙人临凡 → 一念化仙 → 云海破阵完整因果） / 26 页无字原画",
        "bubble_dir": "export_with_bubbles_1080x1620",
        "clean_dir": "export_ready_1080x1620",
        "script": "01_爽版重置完整分镜脚本.md",
        "html": "storyboard_preview.html",
        "zip_bubble": "打包下载_ZIP/EP1_第一话_带对话框成片_28页.zip",
        "zip_clean": "打包下载_ZIP/EP1_第一话_无字纯净原画_26页.zip",
        "labels": {
            "01_village_farewell.jpg": "P01｜村口送别 · 命运原点",
            "01b_ui_old_choices.jpg": "P01b｜原版 A/B/C 三选一界面",
            "01c_ui_shatter_option_D.jpg": "P01c｜旧题碎裂 · 隐藏选项 D「道不在题中」",
            "02_shatter_old_fate.jpg": "P02｜清光破局 · 碎去旧日牢笼",
            "03_misty_mountain_path.jpg": "P03｜四五岁入雾 · 后山无路之巅",
            "04_starry_mountain_spring.jpg": "P04｜静坐观星泉 · 十年心悟",
            "05_childhood_xiaohe.jpg": "P04b｜四五岁幼年小禾 · 荷叶热包子等你下山",
            "06_mist_clears_empty_peak.jpg": "P05｜十年期满 · 雾散唯余古松清风",
            "07_warm_flatbread_doorway.jpg": "P06｜山下烟火 · 今晨刚烙的热干粮",
            "08_sunset_ricefield_walk.jpg": "P07｜夕阳稻田 · 并肩归家",
            "09_evil_cultivator_arrives.jpg": "P08｜昨夜暮色 · 红黑袍邪修闯村",
            "10_one_flick_annihilates_evil.jpg": "P09｜「太吵了」· 弹指灭邪",
            "11_white_immortal_descends.jpg": "P10｜次日清晨 · 白发仙人临凡下判词",
            "12_sky_trembles_xiaohe_curious.jpg": "P11｜清光微起 · 苍穹震颤",
            "13_white_immortal_terrified.jpg": "P12｜仙人失色 · 狼狈遁回搬救兵",
            "14_reaching_hand_to_xiaohe.jpg": "P13｜伸手相牵 · 掌中星尘许长生",
            "15_xiaohe_immortal_transformation.jpg": "P14｜一念化仙 · 仙衣初成，莲纹绽眉",
            "16_floating_above_village.jpg": "P15｜身轻踏云 · 笑别故村",
            "16b_white_immortal_summons_sect.jpg": "P15b｜半路截杀 · 白发仙人捏碎传讯玉符",
            "17_old_immortal_sect_gate.jpg": "P16｜旧仙门钟声大作 · 护山大阵围杀",
            "18_sleeve_shatters_swords.jpg": "P17｜护妻身侧 · 一袖扫碎万柄飞剑",
            "19_splitting_immortal_gate.jpg": "P18｜一指裂天门 · 旧律当众作废",
            "20_nine_heavens_purple_lightning.jpg": "P19｜九霄紫雷降世 · 天威压境",
            "21_lightning_turns_to_petals.jpg": "P20｜掌托神雷 · 化雷海为漫天花路",
            "22_xiaohe_laughs_above_humbled_sect.jpg": "P21｜旧仙门鸦雀无声 · 小禾莞尔回眸",
            "23_walking_into_star_sea.jpg": "P22｜越过九重天 · 步入无边星海",
            "24_interlocked_hands_closeup.jpg": "P23｜十指相扣 · 岁月同归",
            "25_finale_starry_smile.jpg": "P24｜终章定格 · 星海回眸",
        },
    },
    {
        "key": "ep2",
        "title": "第二话：云端仙府 · 凤冠大婚与重塑仙规（27页电影级零断层完全版）",
        "anchor": "ep2",
        "desc": "全 27 页带对话框成片 / 27 页无字原画（一念起仙府 + 暮色动念成亲 + 簪凤钗求亲 + 万里赤霞惊三界 + 十里红绸百鹤迎亲 + 星河夫妻对拜 + 洞房星夜 + 拂袖救人间 + 金旨焚灰仙官骇逃 + 抹平万载旧天碑）",
        "bubble_dir": "第二话/export_with_bubbles_1080x1620",
        "clean_dir": "第二话/export_ready_1080x1620",
        "script": "第二话/01_第二话完整分镜脚本.md",
        "html": "第二话/storyboard_preview_ep2.html",
        "zip_bubble": "打包下载_ZIP/EP2_第二话_带对话框成片_27页.zip",
        "zip_clean": "打包下载_ZIP/EP2_第二话_无字纯净原画_27页.zip",
        "labels": {
            "01_choosing_home_in_clouds.jpg": "E2_01｜星海云巅 · 问她想要怎样的家",
            "02_conjuring_cloud_palace.jpg": "E2_02｜拂袖造洞天 · 云海起琼楼",
            "03_cloud_palace_panoramic.jpg": "E2_03｜九天云端神仙大仙府（锚点04）",
            "04_palace_veranda_flatbread.jpg": "E2_04｜仙府水榭 · 不变的金黄大圆饼",
            "04b_dusk_veranda_wedding_thought.jpg": "E2_04b｜暮色花廊 · 动念补她盛世大婚",
            "05_starlit_wedding_prep.jpg": "E2_05｜星夜悬灯 · 暗布求婚之景",
            "05b_proposal_phoenix_hairpin.jpg": "E2_05b｜云海求亲 · 亲手为她簪金凤钗",
            "05c_crimson_clouds_shock_sects.jpg": "E2_05c｜万里赤霞惊三界 · 旧仙门骇然奔贺",
            "06_sect_elders_offering_gifts.jpg": "E2_06｜玉桥之外 · 旧仙门万仙排班贺喜",
            "06b_red_silk_crane_procession.jpg": "E2_06b｜十里红绸云桥 · 百鹤衔花迎亲",
            "06c_bowing_under_starlit_heaven.jpg": "E2_06c｜天地为证 · 星河之下夫妻对拜",
            "07_entering_bridal_chamber.jpg": "E2_07｜红烛星窗 · 步入真正的新房",
            "08_lifting_real_red_veil.jpg": "E2_08｜轻掀红盖头 · 这一次不再是梦（锚点03）",
            "09_drinking_nuptial_wine.jpg": "E2_09｜合卺交杯 · 饮下真正的合欢酒",
            "09b_wedding_night_starry_window.jpg": "E2_09b｜大婚之夜 · 褪去凤冠推窗共看星河",
            "10_looking_down_at_mortal_storm.jpg": "E2_10｜新婚清晨 · 俯瞰云下人间愁云",
            "11_upper_realm_officials.jpg": "E2_11｜上界司命仙官降临 · 宣读冰冷天条",
            "12_reviving_mortal_world.jpg": "E2_12｜拂袖平人劫 · 枯木逢春生机再续",
            "12b_golden_edict_burns_officials_flee.jpg": "E2_12b｜金旨焚灰 · 仙官骇逃回天宫",
            "13_ascending_heavenly_palace.jpg": "E2_13｜携妻直上九重司命天宫",
            "14_walking_past_frozen_guards.jpg": "E2_14｜踏云入殿 · 万千天兵定身落戟",
            "15_ancient_heavenly_stele.jpg": "E2_15｜司命殿前 · 万载「仙凡殊途」旧天碑",
            "16_wiping_heavenly_stele.jpg": "E2_16｜一指抹旧碑 · 碎锁立新道",
            "17_new_dao_blesses_mortal_world.jpg": "E2_17｜清光洒人间 · 新神仙气象落凡尘",
            "18_leaving_humbled_heaven.jpg": "E2_18｜满殿众仙俯首 · 牵妻洒脱离去",
            "19_returning_to_cloud_palace_sunset.jpg": "E2_19｜夕阳归家 · 云端仙府灯火暖（精修锁定版）",
            "20_finale_tea_in_cloud_palace.jpg": "E2_20｜终章定格 · 仙府花廊煮茶看云",
        },
    },
    {
        "key": "ep3",
        "title": "新第三话：真·A / B / C 线各自重塑完全版（36页）",
        "anchor": "ep3",
        "desc": "全 36 页带对话框成片 / 34 张独特无字纯净原画（回归原版 A/B/C 三条平行分支：真·A 十年成约长成大人真嫁娶 14 页 + 真·B 烟火护妻虎头鞋踏春一指散邪修 11 页 + 真·C 雪夜弃剑十年重逢分吃三个圆饼 11 页）",
        "bubble_dir": "第三话/export_with_bubbles_1080x1620",
        "clean_dir": "第三话/export_ready_1080x1620",
        "script": "第三话/01_第三话完整分镜脚本.md",
        "html": "第三话/storyboard_preview_ep3.html",
        "zip_bubble": "打包下载_ZIP/EP3_第三话_带对话框成片_36页.zip",
        "zip_clean": "打包下载_ZIP/EP3_第三话_无字纯净原画_34页.zip",
        "labels": {
            "01_A01_choice_A_highlight.jpg": "A01｜三选一界面 · 选 A 重来这一世",
            "02_A02_sect_midnight_enlightenment.jpg": "A02｜宗门后山星泉 · 独辟蹊径悟大道",
            "03_A03_first_return_eat_flatbreads.jpg": "A03｜数年后首次归乡 · 掰开热饼洗净病根",
            "04_A04_spring_stream_companionship.jpg": "A04｜常归相伴 · 后山溪水与野花",
            "05_A05_ten_years_adult_xiaohe.jpg": "A05｜十年光阴 · 她健康长成从容大人",
            "06_A06_market_stroll_adult.jpg": "A06｜集市并肩采买 · 烟火人间最踏实",
            "07_A07_courtyard_robes_promise.jpg": "A07｜小院叠衣定终生 · 雷散即十里红妆",
            "08_A08_tribulation_peak_lightning.jpg": "A08｜孤峰绝顶 · 元婴九霄紫雷降临",
            "09_A09_scattering_tribulation_clouds.jpg": "A09｜一指风散紫雷 · 撕碎红烛心魔幻象",
            "10_A10_leaving_sect_freely.jpg": "A10｜挂印离山 · 晨风迎面奔向山脚",
            "11_A11_village_wedding_lanterns.jpg": "A11｜十里红妆迎亲 · 繁盛故村满街祝福",
            "12_A12_real_red_candle_chamber.jpg": "A12｜真实红烛新房 · 这次绝非四百载幻梦",
            "13_A13_lifting_real_red_veil.jpg": "A13｜轻掀红盖头 · 眼眶含泪相触掌温",
            "14_A14_ending_A_eternal_toast.jpg": "A14｜【真·分支 A 结局】十年成约，岁岁不孤",
            "15_B01_choice_B_highlight.jpg": "B01｜三选一界面 · 选 B 留村不入仙门",
            "16_B02_immortal_leaves_quiet_dao.jpg": "B02｜仙人乘云离去 · 稻风间自悟无声大道",
            "17_B03_rice_paddy_cool_water.jpg": "B03｜金稻田埂 · 递上凉水与粗布手巾",
            "18_B04_village_red_wedding.jpg": "B04｜乡邻祝福 · 堂堂正正小院拜天地",
            "19_B05_courtyard_pregnancy_news.jpg": "B05｜廊下喜讯 · 开春添一副小碗筷",
            "20_B06_holding_two_tiger_shoes.jpg": "B06｜饭桌灯下 · 捧起提前纳好的红褐虎头鞋",
            "21_B07_evil_cultivator_at_gate.jpg": "B07｜宿命节点重临 · 红黑袍聚煞邪修闯门",
            "22_B08_shielding_wife_inside_door.jpg": "B08｜拉门护妻 · 把小禾温柔留进暖屋",
            "23_B09_one_finger_erases_evil.jpg": "B09｜院外一指 · 「吵着我娘子和孩子了。散吧。」",
            "24_B10_safe_lantern_reunion.jpg": "B10｜安心回屋 · 灯火下热菜依旧等你洗手",
            "25_B11_ending_B_tiger_shoes_spring.jpg": "B11｜【真·分支 B 结局】烟火护妻，小鞋踏春",
            "26_C01_choice_C_highlight.jpg": "C01｜三选一界面 · 选 C 违心放手远行",
            "27_C02_village_cruel_parting.jpg": "C02｜村口忍痛放手 · 孤身入冷冽山风",
            "28_C03_snow_mountain_awakening.jpg": "C03｜封山第三年 · 雪夜弃剑丢牌另辟新道",
            "29_C04_canyon_slay_evil_bless_home.jpg": "C04｜峡谷截杀邪修 · 顺手寄一缕太初春风回故村",
            "30_C05_refusing_century_edict.jpg": "C05｜震碎百年名册 · 「不熬了，今天下山」",
            "31_C06_prosperous_new_village.jpg": "C06｜十年后新村 · 青砖绿树安居乐业",
            "32_C07_under_tree_floral_glimpse.jpg": "C07｜槐树砖墙拐角 · 一袭粉青春裙映入眼帘",
            "33_C08_recognition_she_still_here.jpg": "C08｜眼底相认 · 就是健康长成大人的她",
            "34_C09_confession_tearing_old_lie.jpg": "C09｜坦诚认错 · 捧出被捂热的旧铁饼",
            "35_C10_three_flatbreads_stay_with_you.jpg": "C10｜三个热圆饼 · 「这回哪儿也不去，陪你吃完」",
            "36_C11_ending_C_blooming_together.jpg": "C11｜【真·分支 C 结局】及时回头，不负今生",
        },
    },
    {
        "key": "extra",
        "title": "特别番外篇：小暖小寒三界寻礼记（一家四口高甜售后）",
        "anchor": "extra",
        "desc": "全 16 页带对话框成片 / 16 页无字原画（第一人称男主视角 × 小禾 × 双胞胎女儿小暖/小寒：东海水晶龙宫 + 新天庭司命阁/司星台 + 重访后山星泉与荷叶包子回调 + 上元灯会秘密生辰礼与小暖唯一暖笑）",
        "bubble_dir": "特别番外篇/export_with_bubbles_1080x1620",
        "clean_dir": "特别番外篇/export_ready_1080x1620",
        "script": "特别番外篇/01_特别番外篇完整分镜脚本.md",
        "html": "特别番外篇/storyboard_preview_extra.html",
        "zip_bubble": "打包下载_ZIP/EP4_特别番外篇_带对话框成片_16页.zip",
        "zip_clean": "打包下载_ZIP/EP4_特别番外篇_无字纯净原画_16页.zip",
        "labels": {
            "01_morning_wakeup_twins.jpg": "EX_01｜云端清晨 · 一冷一热扑醒爹爹",
            "02_secret_gift_list_courtyard.jpg": "EX_02｜仙府花廊 · 悄悄藏起的秘密清单",
            "03_entering_dragon_palace.jpg": "EX_03｜分水入海 · 绚烂东海水晶龙宫",
            "04_dragon_king_pearls.jpg": "EX_04｜龙王献宝 · 满盘明珠当弹珠",
            "05_warm_jade_pearl.jpg": "EX_05｜暗线收集① · 掌心安神暖玉珠",
            "06_new_heavenly_court.jpg": "EX_06｜旧貌换新颜 · 敞开的问心司命阁",
            "07_white_immortal_beard_pull.jpg": "EX_07｜喜剧名场面 · 白发仙人被扯胡子",
            "08_heavenly_seal_contract.jpg": "EX_08｜暗线收集② · 天庭朱印《永远不许分开契》",
            "09_star_lantern_observatory.jpg": "EX_09｜司星观灯台 · 仙鹤衔灯通人间",
            "10_revisiting_star_spring.jpg": "EX_10｜重走悟道雾道 · 云开见星泉",
            "11_twins_at_star_spring.jpg": "EX_11｜星泉嬉水 · 一动一静",
            "12_lotus_leaf_buns_callback.jpg": "EX_12｜山脚回调 · 青绿荷叶热包子",
            "13_mortal_lantern_festival.jpg": "EX_13｜盛世上元灯会 · 小寒骑爹爹肩头",
            "14_xiaohe_wonders_quiet_nuan.jpg": "EX_14｜河畔疑云 · 暖儿怎么一直不笑？",
            "15_birthday_surprise_nuan_smile.jpg": "EX_15｜谜底揭晓 · 小暖唯一一次融化星河的暖笑",
            "16_extra_finale_family_home.jpg": "EX_16｜番外终章 · 万家灯火之上乘云归家",
        },
    },
]


def build_zip(src_rel_dir, zip_rel_path):
    src_abs = os.path.join(ROOT, src_rel_dir)
    zip_abs = os.path.join(ROOT, zip_rel_path)
    files = sorted(glob.glob(os.path.join(src_abs, "*.jpg")))
    with zipfile.ZipFile(zip_abs, "w", compression=zipfile.ZIP_STORED) as zf:
        for f in files:
            zf.write(f, arcname=os.path.basename(f))
    size_mb = os.path.getsize(zip_abs) / (1024 * 1024)
    return len(files), size_mb


def main():
    for old_ep3_zip in glob.glob(os.path.join(ZIP_DIR, "EP3_*.zip")):
        os.remove(old_ep3_zip)

    lines = []
    lines.append("# 《爽！——仙凡有别，这一次我来制作真结局！》全系列完整图库与直接下载目录（正篇三话 + 特别番外篇）\n")
    lines.append("> **告别一张张点进网页找图！** 本页已按 **第一话（28页） / 第二话（27页） / 新第三话·真 A/B/C 线各自重塑完全版（36页） / 特别番外篇（16页）** 完整分区，提供 **① 每话整包一键 ZIP 下载（共 8 个 ZIP，点一下直接下全套）** + **② 全 107 页在线高清图廊预览** + **③ 每张图的带字成片 & 无字纯净原画直链下载**。\n")
    lines.append("> 所有导出图片均严格统一为 **`1080×1620` 标准 Web 基线 JPG（4:2:0）**，通过防画风偏移拼图审计与精确椭圆气泡零溢出校验；新第三话更是重新回归 `orig_refs/` 纯正黑色线稿、手绘排线与低饱和平涂赛璐璐画风。\n")

    lines.append("## 📦 一键整话打包下载总览（最省事，点击直接下载 `.zip`）\n")
    lines.append("| 分区 | 话数主题 | 💬 带对话框成片整包下载 | 🎨 无字纯净原画整包下载 | 完整分镜脚本 |")
    lines.append("| :--- | :--- | :---: | :---: | :---: |")

    zip_meta = {}
    for ep in EPISODES:
        nb, sb = build_zip(ep["bubble_dir"], ep["zip_bubble"])
        nc, sc = build_zip(ep["clean_dir"], ep["zip_clean"])
        zip_meta[ep["key"]] = (nb, sb, nc, sc)
        lines.append(
            f"| [{ep['key'].upper()} 分区](#{ep['anchor']}) "
            f"| **{ep['title']}** "
            f"| [⬇️ 下载全 {nb} 页成片 ({sb:.1f} MB)]({raw_dl_url(ep['zip_bubble'])}) "
            f"| [⬇️ 下载全 {nc} 页原画 ({sc:.1f} MB)]({raw_dl_url(ep['zip_clean'])}) "
            f"| [📄 分镜脚本]({rel_md_path(ep['script'])}) |"
        )
    lines.append("")

    lines.append("### 🚀 快速导航")
    lines.append("- [👉 第一话分区：隐藏选项 D · 破旧仙门（28 页成片 / 26 页原画）](#ep1)")
    lines.append("- [👉 第二话分区：云端仙府 · 凤冠大婚与重塑仙规（27 页成片 / 27 页原画）](#ep2)")
    lines.append("- [👉 新第三话分区：真·A / B / C 线各自重塑完全版（36 页成片 / 34 张独特原画）](#ep3)")
    lines.append("- [👉 特别番外篇分区：小暖小寒三界寻礼记 · 一家四口高甜售后（16 页成片 / 16 页原画）](#extra)")
    lines.append("- [👉 命令行一行全量拉取本地（可选）](#cli)\n")
    lines.append("---\n")

    for ep in EPISODES:
        nb, sb, nc, sc = zip_meta[ep["key"]]
        lines.append(f"<a id=\"{ep['anchor']}\"></a>\n")
        lines.append(f"## {ep['title']}\n")
        lines.append(f"> {ep['desc']}\n")
        lines.append(
            f"**快捷整话打包：** "
            f"[📦 一键下载本话全部 {nb} 页带对话框成片 (.zip, {sb:.1f} MB)]({raw_dl_url(ep['zip_bubble'])}) ｜ "
            f"[🎨 一键下载本话全部 {nc} 页无字纯净原画 (.zip, {sc:.1f} MB)]({raw_dl_url(ep['zip_clean'])}) ｜ "
            f"[📄 查看本话完整脚本]({rel_md_path(ep['script'])})\n"
        )

        lines.append("| 顺序 | 镜号与内容 | 💬 带对话框成片在线预览 | ⬇️ 单图直接下载（右键另存或点击直达原图） |")
        lines.append("| :---: | :--- | :---: | :--- |")

        bub_files = sorted(glob.glob(os.path.join(ROOT, ep["bubble_dir"], "*.jpg")))
        clean_set = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, ep["clean_dir"], "*.jpg"))}

        for idx, bf in enumerate(bub_files, 1):
            fname = os.path.basename(bf)
            bub_rel = f"{ep['bubble_dir']}/{fname}"
            clean_rel = f"{ep['clean_dir']}/{fname}"
            label = ep["labels"].get(fname, fname)
            size_kb = os.path.getsize(bf) // 1024

            preview_img = f'<a href="{raw_dl_url(bub_rel)}"><img src="{rel_md_path(bub_rel)}" width="220" alt="{label}" /></a>'
            dl_links = (
                f"**💬 带对话框成片** (`{size_kb} KB`)<br>"
                f"[⬇️ GitHub 直链下载]({raw_dl_url(bub_rel)}) · [🌐 Raw CDN 直图]({raw_cdn_url(bub_rel)})"
            )
            if fname in clean_set:
                csize_kb = os.path.getsize(os.path.join(ROOT, clean_rel)) // 1024
                dl_links += (
                    f"<br><br>**🎨 无字纯净原画** (`{csize_kb} KB`)<br>"
                    f"[⬇️ GitHub 直链下载]({raw_dl_url(clean_rel)}) · [🌐 Raw CDN 直图]({raw_cdn_url(clean_rel)})"
                )
            else:
                dl_links += "<br><br>*(本页为互动选项 UI 专属页，无单独无字版)*"

            lines.append(f"| **{idx:02d}** | **{label}**<br>`{fname}` | {preview_img} | {dl_links} |")

        lines.append("\n[⬆️ 返回顶部总览](#一键整话打包下载总览最省事点击直接下载-zip)\n")
        lines.append("---\n")

    lines.append("<a id=\"cli\"></a>\n")
    lines.append("## 💻 进阶：一行命令把全系列 107 页成片全部拉到本地电脑\n")
    lines.append("```bash")
    lines.append(f"git clone -b {BRANCH} --single-branch https://github.com/{REPO}.git")
    lines.append("```\n")
    lines.append("克隆后直接打开本地文件夹即可离线查看全部原图、ZIP 包及四个本地双模式交互预览页（`storyboard_preview.html`、`第二话/storyboard_preview_ep2.html`、`第三话/storyboard_preview_ep3.html`、`特别番外篇/storyboard_preview_extra.html`）。\n")

    content = "\n".join(lines)
    for out_name in ("全三话完整图库与直接下载目录.md", "README.md"):
        out_path = os.path.join(ROOT, out_name)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Wrote {out_path} ({len(content)} chars)")


if __name__ == "__main__":
    main()
