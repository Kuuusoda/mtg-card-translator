# MTG Card Translator - 万智牌卡牌中文翻译工具

Claude Code Skill + Python 工具，用于查询万智牌卡牌的官方中文译名。

## 功能特性

- **单卡查询**: 快速查询单张卡牌的中文翻译
- **批量翻译**: 支持Excel文件批量翻译
- **多API源**: Scryfall + 大学院废墟双源备份
- **智能匹配**: 自动匹配最准确的中文版本

## 安装

```bash
cd mtg-card-translator
pip install requests pandas openpyxl
```

## 使用方法

### 作为 Claude Code Skill

```
/mtg-translate Force of Will
/mtg-translate-batch cards.xlsx
```

### 命令行使用

```bash
# 单卡查询
python utils/mtg_translator.py --card "Force of Will"

# 批量翻译Excel
python utils/mtg_translator.py -i input.xlsx -o output.xlsx
```

### Python API

```python
from utils.mtg_translator import MTGCardTranslator

translator = MTGCardTranslator()

# 单卡查询
result = translator.search_scryfall("Force of Will")
print(f"中文名: {result['chinese_name']}")

# 批量翻译
cards = ["Force of Will", "Brain Freeze", "Ad Nauseam"]
results = translator.translate_cards(cards)
```

## 翻译示例

| 英文名称 | 中文翻译 |
|---------|---------|
| Force of Will | 意志之力 |
| Brain Freeze | Brain Freeze |
| Ad Nauseam | 倒胃口 |
| Silence | 封口 |
| Mystic Remora | 神秘鱼阵 |
| Rhystic Study | 琉晶研究 |
| Underworld Breach | 冥界裂隙 |

## API 源

- **Scryfall**: 主要数据源，支持多语言
- **大学院废墟**: 中文社区维护的备用源

## 注意事项

- 部分老卡牌可能没有官方中文翻译
- 简中已停止发行，新卡可能没有简中版本
- API 调用有速率限制，请合理控制请求频率

## License

MIT
