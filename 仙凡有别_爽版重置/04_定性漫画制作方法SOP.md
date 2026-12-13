# 《仙凡有别》定性漫画工业化制作方法 SOP（v4 · 2026-12-13）

> 本方法综合调研业界 AI 漫画一致性方案（IP-Adapter/参考图流、角色 LoRA 流、母图打底流、区域重绘流）后，适配本项目现有工具链（图生图编辑＋多参考锚定＋后期锁色）制定。**核心思想：模型会偷偷回到自己的默认画风，唯一的对策是——参考图分工锚定＋逐字固定块＋单变量修改＋局部修复＋后期锁色＋逐张质检，六道闸口一道都不能省。**

---

## 一、定版母版库（`定版/`，共 11 张，每张有唯一职责）

| 母版 | 职责（参考图分工，一次生成只用它干一件事） |
| :--- | :--- |
| `D01_小禾村装_脸部身份母版` | **身份锚**：脸型/眼型/眉眼比例。凡出小禾必挂 |
| `D02_小禾村装_半身全身母版` | **身形衣饰锚**：发型辫子/衣领布扣/裙/腰带/布袋 |
| `D03_干粮道具母版` | **道具锚**：三个金黄圆饼的形状与色泽 |
| `D04_小禾脸部细节母版` | **五官微调锚**：修复脸部时专用（腮红排线/睫毛/唇） |
| `D05_村装衣饰母版` | **衣饰细节锚**：布扣系法/布袋/裙褶 |
| `D06_白发仙人母版` | 白发仙人身份＋风格锚 |
| `D07_嫁衣小禾母版` | 嫁衣状态小禾锚 |
| `D08_红黑袍邪修母版` | 邪修身份锚 |
| `D09_旧仙门建筑母版` | 仙门红柱灰瓦建筑锚 |
| `D10_九霄雷劫母版` | 雷劫色调构图锚 |
| `D11_村落田园全景母版` | **全局画风锚**：线条/光影/色彩层次/背景画法，凡出图必挂 |

**使用规则**：
1. 每次生成挂 **3–5 张**母版，且**分工明确**：身份 1–2 张＋风格 1 张＋场景/道具 1–2 张。参考图超过 5 张会互相稀释（业界共识）。
2. 同一角色的两张母版若"意见不一致"，**以 D01 为唯一身份真值**。
3. 母版永不重绘、永不替换。要换母版＝作者拍板新定版。

## 二、逐字固定块（每次提示词原样复制，一字不改；只允许改【场景块】）

**【STYLE ANCHOR｜风格锚点块】**（逐字复用，同义词替换都会导致线条粗细/平涂厚涂随机切换）
```
STYLE ANCHOR (verbatim, never deviate): drawn exactly like the original animation frames — clean translucent hand-drawn guofeng comic (清透手绘淡彩国漫): sharp confident dark line art of varying weight; delicate fine pen hatching on fabric folds, hair strands, grass and cheek blush; colors laid in THIN translucent watercolor-like washes — fresh, matte, breathable, light-handed, softly layered, with gentle airbrushed gradient shading and soft-edged shadow shapes; muted natural palette (cream, navy-grey, grass green, warm brown, misty grey-green, soft crimson) with gentle warm-cool light contrast and clear depth layering (crisp fg figure, softer painterly hazy bg); soft matte skin, thin rose-pink slanted hatch-line blush. The paint must look THIN and LIGHT like watercolor over clean line art. NEVER thick oily impasto paint, NEVER heavy half-opaque acrylic brushwork (半厚涂), NEVER dense saturated deep-dark color blocks, NEVER flat lifeless plain fills without shading, NEVER chibi or big-head cute style, NEVER 3D game CG or glossy plastic sheen; gold trims and ornaments = light thin gold lines with soft sheen, moderate detail, NEVER dense realistic metal embroidery, NEVER heavy gold paint.
```

**【CHARACTER LOCK｜角色锁块】**（小禾出镜时逐字复用）
```
CHARACTER LOCK (verbatim, never deviate): oval face slightly LONG, features NOT squeezed tiny on a wide round face; DEEP DARK BROWN irises almost black like dark chocolate, straight upper eyelid, gentle half-lidded look, one tiny highlight per eye, NEVER amber, NEVER orange, NEVER yellow, NEVER light brown, never big round eyes; cheek blush only as thin translucent rose-pink slanted lines, never white scratch marks; small nose and mouth; dark grey-brown hair with soft bangs, ONE thick side braid with red tie always on the LEFT side of the image (her right shoulder, exactly like the original frames); cream cross-collar top with center V opening and two pairs of crossed fabric ties, navy pleated long skirt, red waist sash, grey cloth pouch; no forehead mark in village outfit; five natural fingers on every hand; exactly THREE golden round flatbreads whenever flatbreads appear; gold trims on any gown = elegant painted gold with soft sheen, moderate detail; no text, no bubbles, no watermark.
```

**【场景块】**：每镜唯一允许变化的部分——镜头（远/中/近/特写）＋动作＋场景＋情绪。一次只改 **一个大变量**（见四）。

## 三、单镜生产流水线（七道闸口）

```
⓪ 画幅锁＋底图纯净锁（**底图只允许两种：① 原片 MP4 实拍帧——风格真值；② 已过质检的定版成片。坏图/未过质检的成片 100% 禁止当底图！**用坏图打底＝坏脸坏画风遗传，出更坏的结果。画幅必须 2:3 竖版 1080×1620——画幅由底图决定，参考图不决定画幅！）
→ ① 选底图（原片帧优先）→ ② 挂母版（3–5 张分工）→ ③ 拼提示词（固定块×2 + 场景块）
→ ④ 生成 → ⑤ 锁色后期（tools/palette_lock.py，按同场景母版锁 0.5–0.7 强度）
→ ⑥ 质检闸口（对照母版逐项过）→ 不合格走局部修复
```

**质检 8 项**（任一不过＝修复或重绘）：
0. 画幅＝2:3 竖版（identify 核对尺寸，宽:高＝2:3）
1. 画风＝清透手绘淡彩：线稿＋薄涂透明色＋排线细节＋柔和光影＋景深层次（禁厚涂/半厚涂油彩、禁寡淡简笔平涂、禁3D油光）
2. 眼＝深棕近黑半睁（无金黄大圆眼）
3. 腮红＝粉斜线（无白划痕）
4. 眉心＝村装干净（莲纹仅仙装）
5. 辫＝画面左侧（她右肩）一条＋红绳（无双辫/跳边）——以原片帧为准
6. 手＝五指自然；干粮＝恰好三个
7. 纯净＝无文字气泡水印
8. 色调＝与母版直方图接近（锁色后）

## 四、单变量原则（业界血泪：一次改多变量必崩脸）

- 每次生成相对"已合格图"**只动一个变量**：换场景 → 不换光影；换表情 → 不换镜头。
- 脸崩了**不重写提示词**——重挂身份母版再生成；构图满意只有脸/手坏＝**局部修复**（编辑模式仅重画问题区，提示词只写该区＋"keep everything else identical"）。
- 同一张图迭代时记录：提示词版本／所挂母版／锁色强度／一句话备注（可复现四件套）。

## 五、后期锁色（tools/palette_lock.py）

成片色调漂移（过艳/过灰/色温偏）用 Reinhard LAB 色彩迁移拉回：
```
python3 仙凡有别_爽版重置/tools/palette_lock.py 成片.png 定版/D11_村落田园全景母版.png 成片_锁色.png 0.6
```
- 日景对 D11/D02 锁，夜景/红烛对 D07 锁，雷劫对 D10 锁，仙门对 D09 锁。
- 强度：脸部特写 ≤0.5（防肤色过偏），全景 0.6–0.7。

## 六、剧情优化五则（画风服务于剧情，两手都硬）

1. **先剧本后成片**：每镜一行＝镜头＋动作＋情绪，写不出镜头的戏就重写（沿用 01A/01 分镜脚本体系）。
2. **神回调不注水**：每镜至少回收一个原版意象（干粮/挥手/虎头鞋/三个饼），不为凑数加镜。
3. **零说教**：情绪全靠画面与自然对白，旁白只做"补刀"不做"上课"。
4. **零低级台词**：口语但不油，爽点用行动兑现不用形容词堆。
5. **每镜有推进**：情感/剧情/人物关系至少推进一样，原地踏步的镜合并。

## 七、批量节奏

- 同一批（同场景段落）一次会话内连续生成，**中途不换参考组**；换段落才换场景参考。
- 每批 4–8 张，批后统一走质检＋锁色，再进下一批。
- 崩坏图**单张修复**，已合格图绝不再动。
