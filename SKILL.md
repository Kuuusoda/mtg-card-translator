# MTG Card Translator - Claude Code Skill

## 功能说明

万智牌卡牌中文翻译查询工具，支持从 Scryfall API 和大学院废墟 API 获取官方中文译名。

## 使用方法

### 命令

- `/mtg-translate <英文卡牌名>` - 查询单张卡牌的中文翻译
- `/mtg-translate-batch <excel文件路径>` - 批量翻译Excel文件中的卡牌

### 自然语言触发

- "翻译 [卡牌名]"
- "查询 [卡牌名] 的中文名"
- "[卡牌名] 中文叫什么"

## 工作流程

1. 用户输入英文卡牌名或Excel文件
2. 调用 Scryfall API 查询简体中文版本
3. 如未找到，尝试大学院废墟 API
4. 返回中文译名及卡牌信息

## 输出格式

```
英文名称: Force of Will
中文名称: 意志之力
卡牌类型: 瞬间
系列: 艾玛拉编年史
```

## API 源

- **Scryfall**: https://api.scryfall.com/ (主要)
- **大学院废墟**: https://sbwsz.com/api/ (备用)

## 支持语言

- 简体中文 (zhs)
- 繁体中文 (zht)

## 文件位置

- 主脚本: `utils/mtg_translator.py`
