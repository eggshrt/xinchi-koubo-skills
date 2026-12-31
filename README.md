# 新池 AI 中台 · 团队共用技能仓库（`xinchi-koubo-skills`）

> 面向 AI 中台团队的统一中文技能（Skill）与插件能力分发仓库。采用 **「L0 标签拆解与确认门 → L1 唯一路由总表与负向熔断 → L2 高密度暗号速查卡 → L3 清洁深度归档 + CI 静态门禁」** 四层漏斗架构，**100% 独立自包含、零外部插件依赖、0 死链、防空转可验真**，克隆后即可在 **Codex** 或 **Antigravity** 中直接加载使用。

---

## 一、已发布公用技能清单（人像资产 4-Skill 闭环）

| 技能名称 | 对应环节 | 状态 | 入口文件 | 说明 |
|---|---|---|---|---|
| **`人像资产-通用母图`** | 美妆/影视人像 · 第 1 步（纯身份底座） | 🟢 已发布（v4.2 彻底纯素颜四层路由版） | [skills/人像资产-通用母图/SKILL.md](skills/人像资产-通用母图/SKILL.md) | 瘦身总控 `SKILL.md`（≤3.5k）+ [ROUTING_INDEX.md](skills/人像资产-通用母图/ROUTING_INDEX.md)（内置 Mode-2 与全身锁脸硬熔断）+ **8 张带 Canary 暗号的 L2 生产速查卡**（含清水洁面彻底纯素颜硬锚、跨人种 4C/深肤色与 `#L` 截读锚点）+ **174 份 L3 清洁归档**（骨相78 / 皮肤35 / 发型39 / 体态9 / 净化10 / 脚本3） |
| **`人像资产-穿着与执行图`** | 美妆/影视人像 · 第 2 步（服饰/发型/妆面执行图） | 🟢 已发布（v2.1 四层路由版） | [skills/人像资产-穿着与执行图/SKILL.md](skills/人像资产-穿着与执行图/SKILL.md) | 瘦身总控 `SKILL.md`（≤3.0k）+ [ROUTING_INDEX.md](skills/人像资产-穿着与执行图/ROUTING_INDEX.md)（内置现实禁风格/素颜禁彩妆/群像禁四格熔断）+ **7 张带 Canary 暗号的 L2 生产速查卡**（含欧美/拉美海外现实、北方冬季户外、单 `@图1` 降级与 `#L` 截读锚点）+ **150 份 L3 清洁归档**（现实服饰31 / 服装结构与18风格50 / 妆面44 / 发型协同14 / 四格光学11） |
| `人像资产-使用前状态` | 美妆人像 · 第 3 步 | 🔜 规划中 | — | 复用同套四层漏斗与参考硬熔断，派生皮肤 7 态 + 卡粉轻/中/重 + 妆造减法留白 |
| `人像资产-使用后效果` | 美妆人像 · 第 4 步 | 🔜 规划中 | — | 复用同套四层漏斗，同光场派生全脸或左右半脸高遮盖/提亮/水光对比效果图 |

---

## 二、团队成员如何加载与校验

### 1. 拉取仓库到本机
```bash
git clone https://github.com/eggshrt/xinchi-koubo-skills.git
```

### 2. 在 **Codex** 中直接软链接加载（`git pull` 即自动同步最新版）
```bash
ln -s "/你的本机路径/xinchi-koubo-skills/skills/人像资产-通用母图" ~/.codex/skills/人像资产-通用母图
ln -s "/你的本机路径/xinchi-koubo-skills/skills/人像资产-穿着与执行图" ~/.codex/skills/人像资产-穿着与执行图
```

### 3. 在 **Antigravity** 中零复制挂载
在 `~/.gemini/config/skills.json` 中添加本仓库的 `skills/` 目录：
```json
{
  "paths": [
    {
      "path": "/你的本机路径/xinchi-koubo-skills/skills",
      "include_only": ["人像资产-通用母图", "人像资产-穿着与执行图"]
    }
  ]
}
```

### 4. 改版前必跑静态红队 CI 门禁（零依赖）
```bash
python3 scripts/audit_skills.py --strict-l2
```

---

## 三、仓库目录约定

```text
xinchi-koubo-skills/
├── README.md                        # 团队总入口与加载指南
├── scripts/
│   └── audit_skills.py              # 12 道红队静态门禁校验脚本（0死链/0毒丸/L2暗号/L3截读/5400K同侧光/去伪素颜）
├── skills/                          # 独立自包含公用技能目录
│   ├── 人像资产-通用母图/           # v4.2（SKILL + ROUTING_INDEX + 8张L2卡 + 174份L3归档 + 冷备示范）
│   └── 人像资产-穿着与执行图/       # v2.1（SKILL + ROUTING_INDEX + 7张L2卡 + 150份L3归档 + 冷备示范）
└── plugins/                         # 4 技能成型后的整包插件发布区
```
