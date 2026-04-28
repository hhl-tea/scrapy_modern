import asyncio
import aiohttp
import json
import os
from bs4 import BeautifulSoup


async def fetch_article(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as response:
            html = await response.text()
            return html


def extract_article(html):
    soup = BeautifulSoup(html, 'html.parser')

    title = None
    for tag in soup.find_all(['h1', 'title']):
        if tag.get_text(strip=True):
            title = tag.get_text(strip=True)
            break

    content_tags = soup.find_all('p')
    content = '\n'.join([p.get_text(strip=True) for p in content_tags if p.get_text(strip=True)])

    if not content:
        content = soup.get_text(strip=True)[:5000]

    return {
        'title': title,
        'content': content,
    }


async def main():
    url = 'https://www.xuexi.cn/xxqg.html?id=a2543113741d4a2285f86f88f0afd87f'

    print(f'正在爬取: {url}')
    html = await fetch_article(url)

    article = extract_article(html)
    article['url'] = url

    os.makedirs('./test', exist_ok=True)
    output_file = './test/article.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(article, f, ensure_ascii=False, indent=2)

    print(f'已保存到: {output_file}')
    print(f'标题: {article["title"]}')
    print(f'内容长度: {len(article["content"])} 字符')


if __name__ == '__main__':
    asyncio.run(main())
