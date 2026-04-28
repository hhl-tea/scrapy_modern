import requests
import json
import os

# 学习强国的文章 API
url = 'https://www.xuexi.cn/xxqg.html?id=a2543113741d4a2285f86f88f0afd87f'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://www.xuexi.cn/'
}

response = requests.get(url, headers=headers)

os.makedirs('./test', exist_ok=True)

# 保存原始 HTML
with open('./test/raw.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

print(f'状态码: {response.status_code}')
print(f'内容长度: {len(response.text)}')
print(f'已保存原始 HTML 到 ./test/raw.html')
print('\n前 500 字符:')
print(response.text[:500])
