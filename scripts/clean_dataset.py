"""Copy and triage five batik classes without altering D:\\BI\\pcvkdataset."""
from __future__ import annotations
import csv, hashlib, shutil
from collections import Counter
from pathlib import Path
import cv2
import numpy as np

SOURCE=Path(r"D:\BI\pcvkdataset"); OUTPUT=Path(r"D:\BI\pcvkdataset_clean")
REPORTS=OUTPUT/"_reports"
CLASSES={"batik-parang":"parang","batik-kawung":"kawung","batik-megamendung":"megamendung","batik-cendrawasih":"cendrawasih","batik-ceplok":"ceplok"}
EXTENSIONS={".jpg",".jpeg",".png",".bmp",".webp"}

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def hashes(img):
    gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY); a=cv2.resize(gray,(8,8),interpolation=cv2.INTER_AREA); d=cv2.resize(gray,(9,8),interpolation=cv2.INTER_AREA)
    return int("".join("1" if x else "0" for x in (a>=a.mean()).flat),2),int("".join("1" if x else "0" for x in (d[:,1:]>=d[:,:-1]).flat),2)
def dist(a,b): return (a^b).bit_count()
def skin(img):
    y=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb); return np.count_nonzero(cv2.inRange(y,np.array([0,133,77],np.uint8),np.array([255,173,127],np.uint8)))/y.shape[0]/y.shape[1]
def person(img,face,hog):
    signals=[]; gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    if len(face.detectMultiScale(gray,1.1,5,minSize=(30,30))): signals.append("haar_face")
    h,w=img.shape[:2]; scaled=cv2.resize(img,(max(64,round(w*512/h)),512)); _,weights=hog.detectMultiScale(scaled,winStride=(8,8),padding=(8,8),scale=1.05)
    if len(weights): signals.append("hog_person")
    if skin(img)>=.18: signals.append("high_skin_ratio")
    return signals
def copy(category,label,source):
    folder=OUTPUT/category/label; folder.mkdir(parents=True,exist_ok=True); target=folder/source.name; n=2
    while target.exists(): target=folder/f"{source.stem}_{n}{source.suffix}"; n+=1
    shutil.copy2(source,target); return target
def sheet(paths,title,target):
    if not paths:return
    canvas=np.full((((len(paths)+4)//5)*205+46,950,3),255,np.uint8); cv2.putText(canvas,title,(12,28),cv2.FONT_HERSHEY_SIMPLEX,.7,(30,30,30),2)
    for i,path in enumerate(paths):
        img=cv2.imread(str(path));
        if img is None:continue
        row,col=divmod(i,5); x,y=col*190+15,row*205+42; canvas[y:y+160,x:x+160]=cv2.resize(img,(160,160),interpolation=cv2.INTER_AREA); cv2.putText(canvas,path.name[:24],(x,y+182),cv2.FONT_HERSHEY_SIMPLEX,.38,(30,30,30),1)
    target.parent.mkdir(parents=True,exist_ok=True); cv2.imwrite(str(target),canvas)

def main():
    OUTPUT.mkdir(parents=True,exist_ok=True); REPORTS.mkdir(parents=True,exist_ok=True)
    face=cv2.CascadeClassifier(str(Path(cv2.data.haarcascades)/"haarcascade_frontalface_default.xml")); hog=cv2.HOGDescriptor(); hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    rows=[]; kept=[]; seen={}; reviews={v:[] for v in CLASSES.values()}
    for source_folder,label in CLASSES.items():
        for source in sorted((SOURCE/source_folder).iterdir()):
            if not source.is_file() or source.suffix.lower() not in EXTENSIONS:continue
            base={"source":str(source),"class":label,"file":source.name}; img=cv2.imread(str(source))
            if img is None:
                target=copy("_removed/unreadable",label,source); rows.append({**base,"decision":"removed","reason":"unreadable","target":str(target)});continue
            if min(img.shape[:2])<64:
                target=copy("_removed/tiny",label,source); rows.append({**base,"decision":"removed","reason":"short_side_below_64","target":str(target)});continue
            digest=sha(source)
            if digest in seen:
                target=copy("_removed/exact_duplicate",label,source); rows.append({**base,"decision":"removed","reason":"exact_duplicate","target":str(target),"match":seen[digest]["source"]});continue
            ah,dh=hashes(img); candidate=None
            for item in kept:
                d=min(dist(ah,item["ah"]),dist(dh,item["dh"]))
                if d<=5 and (candidate is None or d<candidate[0]):candidate=(d,item)
            if candidate:
                d,item=candidate; category="_removed/near_duplicate" if item["class"]==label else "_review/cross_label_duplicate"; target=copy(category,label,source); decision="removed" if category.startswith("_removed") else "review"; rows.append({**base,"decision":decision,"reason":category.split("/")[-1],"target":str(target),"match":item["source"],"hash_distance":d})
                if decision=="review":reviews[label].append(target)
                continue
            signals=person(img,face,hog)
            if signals:
                target=copy("_review/possible_person",label,source); rows.append({**base,"decision":"review","reason":"+".join(signals),"target":str(target)});reviews[label].append(target);continue
            target=copy("clean",label,source); item={"source":str(source),"class":label,"ah":ah,"dh":dh};kept.append(item);seen[digest]=item;rows.append({**base,"decision":"kept","reason":"passed_automatic_checks","target":str(target)})
    fields=sorted({k for r in rows for k in r})
    with (OUTPUT/"cleaning_log.csv").open("w",newline="",encoding="utf-8") as f: writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    with (OUTPUT/"cleaning_summary.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f);writer.writerow(["class","decision","reason","count"])
        for key,value in sorted(Counter((r["class"],r["decision"],r["reason"]) for r in rows).items()):writer.writerow([*key,value])
    for label in CLASSES.values():
        for kind,paths in [("review",reviews[label]),("clean",sorted((OUTPUT/"clean"/label).glob("*")))]:
            for page,start in enumerate(range(0,len(paths),25),1):sheet(paths[start:start+25],f"{label}: {kind}",REPORTS/kind/f"{label}_{page:02d}.jpg")
    print("Complete",OUTPUT)
if __name__=="__main__":main()
