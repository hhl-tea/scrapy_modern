import json
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# 读取 JSON 数据
with open('./test/article.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 创建 Word 文档
doc = Document()

# 添加标题
title = doc.add_heading('习近平在中国共产党第二十次全国代表大会上的报告', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# 添加发布时间
if data.get('publish_time'):
    time_para = doc.add_paragraph(f"发布时间：{data['publish_time']}")
    time_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

# 添加正文
content = data.get('content', '')
paragraphs = content.split('\n')

for para_text in paragraphs:
    if para_text.strip():
        para = doc.add_paragraph(para_text.strip())
        para.paragraph_format.line_spacing = 1.5

# 保存文档
doc.save('./test/二十大报告.docx')
print('已保存为: ./test/二十大报告.docx')
