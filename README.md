# 新池 AI 中台 · 团队共用技能仓库（`xinchi-koubo-skills`）

> 面向 AI 中台团队的统一 Skill 与插件能力分发仓库。所有入库 Skill 均要求 **100% 独立自包含、零外部插件依赖、0 死链**，团队成员克隆后即可在 **Codex** 或 **Antigravity** 中直接加载使用。

---

## 一、已发布公用 Skill 清单

| Skill 名称 | 中文定位 | 状态 | 路径 | 说明 |
|---|---|---|---|---|
| **`step0-char-base`** | **通用真实人物母图（Step 0）** | 🟢 已发布（公用版 v1.0） | [skills/step0-char-base/SKILL.md](skills/step0-char-base/SKILL.md) | 9:16 胸以上为主权重（支持按需扩展半身/全身）、18% 中性灰纯色无缝背景、内置 64 份分层人像与穿搭知识原件，支持批量防撞脸裂变 |
| `step1-char-before` | 人物产品使用前状态（Step 1） | 🔜 规划中 | — | 基于母图派生皮肤 7 态 + 卡粉轻/中/重 + 妆造减法留白 |
| `step2-char-after` | 人物产品使用后效果（Step 2） | 🔜 规划中 | — | 基于母图/使用前派生全脸或左右半脸对比效果图 |

> 待 `Step 0–2` 全部验收完成后，将在 `plugins/` 目录下统一打包成完整的「美妆人物资产插件（`koubo-character-plugin`）」供一键安装。

---

## 二、团队成员如何加载使用

### 1. 拉取仓库到本机（先确保已获得本私有仓库访问权限）
```bash
git clone https://github.com/eggshrt/xinchi-koubo-skills.git
```

### 2. 在 **Antigravity** 中零复制挂载（推荐）
在 `~/.gemini/config/skills.json` 中添加本仓库的 `skills/` 目录（可按需用 `include_only` 指定加载哪几个）：
```json
{
  "paths": [
    {
      "path": "/你的本机路径/xinchi-koubo-skills/skills",
      "include_only": ["step0-char-base"]
    }
  ]
}
```

### 3. 在 **Codex** 中直接加载
将需要的单个 Skill 软链接到 `~/.codex/skills/` 即可（后续只需在仓库目录执行 `git pull` 即可自动同步最新版）：
```bash
ln -s "/你的本机路径/xinchi-koubo-skills/skills/step0-char-base" ~/.codex/skills/step0-char-base
```

---

## 三、仓库目录约定

```text
xinchi-koubo-skills/
├── README.md                    # 团队总入口与加载指南
├── skills/                      # 独立自包含的公用 Skill 目录（每个子目录即 1 个完整 Skill）
│   └── step0-char-base/         # Step 0 通用真实人物母图（69 份完整文件）
└── plugins/                     # 成熟 Skill 组合成套后的插件打包区
```

## 四、更新同步（团队日常拉取最新版）
```bash
cd xinchi-koubo-skills && git pull
```
