"""Offline HTML audit: no network, no dependencies."""
import argparse, json
from html.parser import HTMLParser
from pathlib import Path
class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title=[]; self.headings=[]; self.meta=[]; self.canonical=[]; self.links=[]; self.images=[]; self.schema=[]; self.state=None; self.buf=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag in ('title','h1','h2','h3') or (tag=='script' and (a.get('type') or '').lower()=='application/ld+json'):
            self.state=tag; self.buf=[]
        if tag=='meta': self.meta.append(a)
        if tag=='link' and 'canonical' in (a.get('rel') or '').lower().split(): self.canonical.append(a.get('href'))
        if tag=='a' and a.get('href'): self.links.append(a['href'])
        if tag=='img': self.images.append({'src':a.get('src'),'alt_present':'alt' in a})
    def handle_data(self,data):
        if self.state: self.buf.append(data)
    def handle_endtag(self,tag):
        if tag!=self.state: return
        value=''.join(self.buf).strip()
        if tag=='title': self.title.append(value)
        elif tag=='script':
            try: self.schema.append({'syntax_valid':True,'data':json.loads(value)})
            except ValueError as e: self.schema.append({'syntax_valid':False,'error':str(e)})
        else: self.headings.append({'tag':tag,'text':value})
        self.state=None
def analyze(html):
    p=Audit(); p.feed(html); p.close()
    return {'titles':p.title,'headings':p.headings,'meta':p.meta,'canonical':p.canonical,'links':p.links,'images':p.images,'json_ld':p.schema,'limitations':['Static HTML only; does not establish indexing, rendered content, schema eligibility or performance.']}
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('html',type=Path); args=parser.parse_args()
    if args.html.stat().st_size>10000000: parser.error('Input exceeds 10 MB')
    print(json.dumps(analyze(args.html.read_text(encoding='utf-8')),ensure_ascii=False,indent=2))
