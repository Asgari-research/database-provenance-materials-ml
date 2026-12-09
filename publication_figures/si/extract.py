"""Read plotted values back out of a vector figure: bars (rects) and markers, mapped through the tick labels."""
import pdfplumber, re, sys, numpy as np
def ticks(words, axis, region):
    x0,x1,y0,y1=region; out=[]
    for w in words:
        t=w['text'].replace('−','-').replace('−','-')
        if re.fullmatch(r'-?\d+(\.\d+)?',t) and x0<=w['x0']<=x1 and y0<=w['top']<=y1:
            out.append(((w['x0']+w['x1'])/2 if axis=='x' else (w['top']+w['bottom'])/2, float(t)))
    return out
def fit(tk):
    tk=sorted(set(tk)); 
    if len(tk)<2: return None
    p=np.polyfit([a for a,_ in tk],[b for _,b in tk],1); return lambda v: p[0]*v+p[1]
def dump(path, page=0):
    pdf=pdfplumber.open(path); pg=pdf.pages[page]
    return pg, pg.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=['size'])
if __name__=='__main__':
    pg,words=dump(sys.argv[1]); print(pg.width,pg.height, len(pg.rects), len(pg.curves), len(pg.lines))
    for w in words: print(round(w['x0'],1),round(w['top'],1),w['text'])
