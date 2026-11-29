# 公开电子书来源

书名模式下，尝试从公开书库自动取得全文。以下按自动化可行性分级。

## 可自动搜寻（有 API 或结构化查询介面）

优先顺序由上至下。找到匹配结果即停止搜寻。

| 书库 | API / 查询方式 | 格式 | 收录范围 |
|------|---------------|------|---------|
| Project Gutenberg | Gutendex API（见下方） | TXT, EPUB | 70,000+ 册公共领域书籍，含 444+ 册中文古典文学 |
| Standard Ebooks | 网页查询：`https://standardebooks.org/ebooks?query={书名}` | EPUB | 公共领域书籍高品质重制版，仅英文书 |
| Open Library | API：`curl -s "https://openlibrary.org/search.json?title={书名}"` → 可取得书籍资讯与借阅连结 | EPUB, PDF | 数百万册，借阅制（需登入），部分可直接下载 |

### Gutendex API 搜寻指引

**关键：中文书必须加 `languages=zh` 参数，否则搜寻不到。**

Gutendex 的 `search` 参数对 CJK（中日韩）字元支援有限。不加语言过滤时，中文字元搜寻会回传 0 笔结果。加上 `languages=zh` 后，API 能正确搜寻中文书名。

```
# 中文书（必须加 languages=zh）
https://gutendex.com/books?languages=zh&search=老残游记     → 3 笔结果
https://gutendex.com/books?languages=zh&search=红楼梦       → 命中
https://gutendex.com/books?languages=zh&search=西游记       → 命中

# 英文书（不需要 languages 参数）
https://gutendex.com/books?search=great+gatsby              → 命中

# 错误做法（会失败）
https://gutendex.com/books?search=老残游记                   → 0 笔结果
https://gutendex.com/books?search=lao+can+travels            → 命中无关书籍
```

**搜寻规则**：
1. 判断书名语言：中文 → 加 `languages=zh`；英文 → 不加
2. **严禁自行翻译书名**：不要把中文书名翻成英文或拼音再搜寻，直接用原始书名
3. 若书名是日文，加 `languages=ja`；其他语言同理

### 完整搜寻范例

```bash
# 中文书搜寻
curl -s "https://gutendex.com/books?languages=zh&search=老残游记" | python3 -c "
import json, sys
data = json.load(sys.stdin)
print(f'找到 {data[\"count\"]} 笔结果')
for book in data.get('results', []):
    print(f\"ID: {book['id']}, Title: {book['title']}, Author: {book['authors'][0]['name'] if book['authors'] else 'Unknown'}\")
    formats = book.get('formats', {})
    for fmt in ['text/plain; charset=utf-8', 'text/plain', 'application/epub+zip']:
        if fmt in formats:
            print(f\"  {fmt}: {formats[fmt]}\")
"
```

**回传结果处理**：
1. 检查 `results` 阵列是否有匹配书籍（比对书名与作者）
2. 优先取 `text/plain; charset=utf-8` 格式（可直接读取，无需转换）
3. 次选 `application/epub+zip`（需 extract-text.py 处理）
4. 下载后直接进入标准分析流程

### Gutenberg 中文书库概览

Gutenberg 收录约 444 册中文书籍，主要为晚清至民国时期的古典文学，包括：
- 四大名著：《红楼梦》《西游记》《三国演义》《水浒传》
- 晚清小说：《老残游记》《孽海花》《儒林外史》
- 文学评论：《中国小说史略》（鲁迅）
- 历史文献：《汉书》《徐霞客游记》
- 笔记小说：《阅微草堂笔记》《池北偶谈》

## 手动推荐（自动搜寻无结果时，告知使用者可自行查找）

以下书库提供可下载的电子书，但无稳定 API，需使用者自行操作：

| 书库 | URL | 格式 | 说明 |
|------|-----|------|------|
| Internet Archive | https://archive.org | 多格式 | 数百万册扫描书与公共领域书籍 |
| ManyBooks | https://manybooks.net | EPUB, PDF | 50,000+ 册多格式公共领域书 |
| Feedbooks | https://www.feedbooks.com | EPUB | 公共领域 + 独立作者授权作品 |
| Obooko | https://www.obooko.com | EPUB, PDF | 作者主动授权的免费书籍 |
| Smashwords | https://www.smashwords.com | 多格式 | 自助出版平台，部分免费 |
| Baen Free Library | https://www.baen.com/library | EPUB, MOBI | 出版社释出的科幻奇幻作品 |
| HathiTrust | https://www.hathitrust.org | PDF | 学术机构联合，公共领域部分可下载 |
| Wikibooks | https://en.wikibooks.org | EPUB, PDF | 开放教科书与教学材料 |
| Wikisource | https://wikisource.org | 多格式 | 历史文献与文学文本，多语言 |

## 限制说明

- 可自动搜寻的书库主要收录**公共领域书籍**（美国著作权法下多为 1928 年前出版）
- 现代书籍（商业、自我成长、科普）几乎不在这些书库中
- 此功能为**锦上添花**：碰巧有全文时提升分析品质，无全文时回退到「依公开资料」模式
