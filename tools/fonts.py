"""Subset the two handwriting fonts to the characters in use. Usage: fonts.py Gaegu-Bold.ttf LXGWWenKai.ttf GowunDodum-Regular.ttf"""
import sys,re,pathlib,subprocess,json
R=pathlib.Path(__file__).resolve().parent.parent
t=''.join((R/'docs/exo'/f'app.{l}.js').read_text() for l in('hans','hant'))+''.join(p.read_text() for p in (R/'versions').glob('*/config.json'))
print(len(set(t)))
han=''.join(sorted(set(re.findall(r'[\u2000-\u206f\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]',t))))
from fontTools.ttLib import TTFont
from fontTools import subset
import io
def sub(src,chars,out):
    o=subset.Options();o.flavor='woff2';o.layout_features=['*'];o.hinting=False;f=subset.load_font(src,o);s=subset.Subsetter(o);s.populate(text=chars);s.subset(f);subset.save_font(f,out,o)
sub(sys.argv[2],han,str(R/'src/fonts/zh.woff2'))
sub(sys.argv[1],''.join(sorted({c for c in t if c<'\u0100' or '\u3130'<=c<='\u318f' or '\uac00'<=c<='\ud7a3'})),str(R/'src/fonts/ko.woff2'))
D=json.loads(re.search(r'const DATA=(.*?);\n',(R/'docs/exo/app.hans.js').read_text()).group(1))
sub(sys.argv[3],''.join(sorted(set(''.join(c['pron']+c['rom']+''.join(c.get('bad',[])) for c in D['cards'])+' []ㅡ'))),str(R/'src/fonts/pr.woff2'))
