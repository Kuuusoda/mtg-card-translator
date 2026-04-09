#!/usr/bin/env python3
"""
万智牌卡牌中文翻译查询工具
支持多个API源：Scryfall、大学院废墟(mtgch)、卡牌数据库
"""

import requests
import json
import time
import sys
from typing import Optional, Dict, List
import pandas as pd


class MTGCardTranslator:
    """万智牌卡牌翻译器 - 支持多个API源"""

    def __init__(self, delay: float = 0.1):
        """
        初始化翻译器

        Args:
            delay: 请求间隔时间（秒），避免请求过快
        """
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def search_scryfall(self, english_name: str, lang: str = 'zhs') -> Optional[Dict]:
        """
        使用 Scryfall API 搜索卡牌

        Args:
            english_name: 卡牌英文名称
            lang: 语言代码 (zhs=简体中文, zht=繁体中文)

        Returns:
            卡牌信息字典
        """
        try:
            # 首先搜索英文卡获取 Oracle ID
            url = "https://api.scryfall.com/cards/named"
            params = {'exact': english_name}

            response = self.session.get(url, params=params, timeout=10)

            if response.status_code == 404:
                params['fuzzy'] = params.pop('exact')
                response = self.session.get(url, params=params, timeout=10)

            response.raise_for_status()
            en_data = response.json()

            oracle_id = en_data.get('oracle_id')
            if not oracle_id:
                return None

            # 然后用 Oracle ID 搜索中文版本
            search_url = "https://api.scryfall.com/cards/search"
            search_params = {
                'q': f'oracleid:{oracle_id} lang:{lang}',
                'order': 'released',
                'dir': 'desc'
            }

            cn_response = self.session.get(search_url, params=search_params, timeout=10)

            if cn_response.status_code == 404:
                # 没有找到中文版本，返回英文
                return {
                    'english_name': en_data.get('name', english_name),
                    'chinese_name': en_data.get('name', english_name),
                    'type': en_data.get('type_line', ''),
                    'set': en_data.get('set_name', ''),
                    'lang': 'en'
                }

            cn_response.raise_for_status()
            cn_data = cn_response.json()

            if cn_data.get('data') and len(cn_data['data']) > 0:
                card = cn_data['data'][0]
                printed_name = card.get('printed_name', '')
                if not printed_name and 'card_faces' in card:
                    printed_name = card['card_faces'][0].get('printed_name', '')

                return {
                    'english_name': en_data.get('name', english_name),
                    'chinese_name': printed_name or card.get('name', english_name),
                    'type': card.get('type_line', en_data.get('type_line', '')),
                    'set': card.get('set_name', ''),
                    'lang': card.get('lang', lang)
                }

            # 没有找到中文版本
            return {
                'english_name': en_data.get('name', english_name),
                'chinese_name': en_data.get('name', english_name),
                'type': en_data.get('type_line', ''),
                'set': en_data.get('set_name', ''),
                'lang': 'en'
            }

        except requests.RequestException as e:
            print(f"Scryfall请求错误: {e}", file=sys.stderr)
            return None
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}", file=sys.stderr)
            return None
        finally:
            time.sleep(self.delay)

    def search_mtgch(self, english_name: str) -> Optional[Dict]:
        """
        使用大学院废墟 API 搜索卡牌

        Args:
            english_name: 卡牌英文名称

        Returns:
            卡牌信息字典
        """
        try:
            # 大学院废墟 API
            url = "https://sbwsz.com/api/card/search"
            params = {
                'q': english_name
            }

            response = self.session.get(url, params=params, timeout=10)

            if response.status_code == 404:
                return None

            response.raise_for_status()
            data = response.json()

            if isinstance(data, list) and len(data) > 0:
                card = data[0]
                return {
                    'english_name': card.get('name', english_name),
                    'chinese_name': card.get('name_cn', '') or card.get('printed_name', ''),
                    'type': card.get('type', ''),
                    'set': card.get('set', ''),
                    'source': 'mtgch'
                }
            elif isinstance(data, dict) and data.get('data'):
                card = data['data'][0]
                return {
                    'english_name': card.get('name', english_name),
                    'chinese_name': card.get('name_cn', '') or card.get('printed_name', ''),
                    'type': card.get('type', ''),
                    'set': card.get('set', ''),
                    'source': 'mtgch'
                }

            return None

        except requests.RequestException as e:
            print(f"MTGCH请求错误: {e}", file=sys.stderr)
            return None
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}", file=sys.stderr)
            return None
        finally:
            time.sleep(self.delay)

    def search_card(self, english_name: str, prefer_source: str = 'scryfall') -> Optional[Dict]:
        """
        搜索卡牌（自动选择API源）

        Args:
            english_name: 卡牌英文名称
            prefer_source: 优先使用的API源 ('scryfall' 或 'mtgch')

        Returns:
            卡牌信息字典
        """
        if prefer_source == 'scryfall':
            result = self.search_scryfall(english_name)
            if result and result['chinese_name'] != result['english_name']:
                return result
            # 如果Scryfall没有找到中文，尝试MTGCH
            return self.search_mtgch(english_name) or result
        else:
            result = self.search_mtgch(english_name)
            if result:
                return result
            return self.search_scryfall(english_name)

    def translate_cards(self, card_names: List[str]) -> Dict[str, Optional[Dict]]:
        """
        批量翻译卡牌名称

        Args:
            card_names: 英文卡牌名称列表

        Returns:
            翻译结果字典 {英文名称: 卡牌信息}
        """
        results = {}
        total = len(card_names)

        for i, name in enumerate(card_names, 1):
            print(f"[{i}/{total}] 查询: {name}...", end=' ', flush=True)

            result = self.search_card(name)
            if result and result.get('chinese_name'):
                results[name] = result
                print(f"✓ {result['chinese_name']}")
            else:
                results[name] = None
                print("✗ 未找到")

        return results

    def translate_cards(self, card_names: List[str]) -> Dict[str, Optional[Dict]]:
        """
        批量翻译卡牌名称

        Args:
            card_names: 英文卡牌名称列表

        Returns:
            翻译结果字典 {英文名称: 卡牌信息}
        """
        results = {}
        total = len(card_names)

        for i, name in enumerate(card_names, 1):
            print(f"[{i}/{total}] 查询: {name}...", end=' ', flush=True)

            result = self.search_card(name)
            if result:
                results[name] = result
                print(f"✓ {result['chinese_name']}")
            else:
                results[name] = None
                print("✗ 未找到")

        return results


def translate_from_excel(input_file: str, output_file: str, card_column: str = '英文名称'):
    """
    从Excel文件读取卡牌列表并翻译

    Args:
        input_file: 输入Excel文件路径
        output_file: 输出Excel文件路径
        card_column: 卡牌名称所在列名
    """
    print(f"读取文件: {input_file}")
    df = pd.read_excel(input_file)

    if card_column not in df.columns:
        print(f"错误: 列 '{card_column}' 不存在，可用列: {df.columns.tolist()}")
        return

    card_names = df[card_column].dropna().unique().tolist()
    print(f"找到 {len(card_names)} 张卡牌需要翻译\n")

    translator = MTGCardTranslator(delay=0.3)
    results = translator.translate_cards(card_names)

    # 添加中文名称列
    df['官方中文名称'] = df[card_column].apply(
        lambda x: results[x]['chinese_name'] if x in results and results[x] else ''
    )

    # 保存结果
    df.to_excel(output_file, index=False)
    print(f"\n翻译完成，结果已保存至: {output_file}")

    # 显示未找到的卡牌
    not_found = [name for name, info in results.items() if info is None or not info.get('chinese_name')]
    if not_found:
        print(f"\n以下 {len(not_found)} 张卡牌未找到中文翻译:")
        for name in not_found:
            print(f"  - {name}")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='万智牌卡牌中文翻译工具')
    parser.add_argument('--input', '-i', help='输入Excel文件路径')
    parser.add_argument('--output', '-o', help='输出Excel文件路径')
    parser.add_argument('--column', '-c', default='英文名称', help='卡牌名称列名 (默认: 英文名称)')
    parser.add_argument('--card', help='单卡查询模式：输入英文卡牌名')
    parser.add_argument('--source', '-s', default='scryfall', choices=['scryfall', 'mtgch'],
                        help='API源选择 (默认: scryfall)')

    args = parser.parse_args()

    if args.card:
        # 单卡查询模式
        translator = MTGCardTranslator()
        if args.source == 'scryfall':
            result = translator.search_scryfall(args.card)
        else:
            result = translator.search_mtgch(args.card)

        if result:
            print(f"\n英文名称: {result['english_name']}")
            print(f"中文名称: {result['chinese_name']}")
            print(f"卡牌类型: {result['type']}")
            print(f"系列: {result['set']}")
        else:
            print(f"未找到卡牌: {args.card}")

    elif args.input and args.output:
        # Excel批量翻译模式
        translate_from_excel(args.input, args.output, args.column)

    else:
        # 示例：翻译Blue Farm核心卡牌
        print("=" * 60)
        print("万智牌卡牌中文翻译工具")
        print("=" * 60)
        print("\n使用示例:")
        print("  单卡查询: python mtgch_card_translator.py --card 'Force of Will'")
        print("  批量翻译: python mtgch_card_translator.py -i input.xlsx -o output.xlsx")
        print("  指定API源: python mtgch_card_translator.py --card 'Force of Will' --source scryfall")
        print("\n演示模式：翻译Blue Farm核心卡牌\n")

        test_cards = [
            "Force of Will",
            "Brain Freeze",
            "Ad Nauseam",
            "Silence",
            "Mystic Remora",
            "Rhystic Study",
            "Demonic Consultation",
            "Underworld Breach",
            "Thassa's Oracle",
            "Lion's Eye Diamond"
        ]

        translator = MTGCardTranslator(delay=0.5)
        results = translator.translate_cards(test_cards)

        print("\n" + "=" * 60)
        print("翻译结果汇总")
        print("=" * 60)
        for en_name, info in results.items():
            if info and info.get('chinese_name'):
                print(f"{en_name:<30} -> {info['chinese_name']}")
            else:
                print(f"{en_name:<30} -> [未找到]")


if __name__ == '__main__':
    main()
