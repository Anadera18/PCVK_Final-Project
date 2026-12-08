"""Admit visually approved Commons candidates after duplicate checks."""
from __future__ import annotations
import csv, shutil
from pathlib import Path
import cv2
import numpy as np

ROOT=Path(r"D:\BI\pcvkdataset_clean")
REJECT={"kawung":{"commons_74976835_Batik_Kawung_Cushion.jpg.jpg"}}
def hashes(img):
    gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY);a=cv2.resize(gray,(8,8),interpolation=cv2.INTER_AREA);d=cv2.resize(gray,(9,8),interpolation=cv2.INTER_AREA)
    return int("".join("1" if x else "0" for x in (a>=a.mean()).flat),2),int("".join("1" if x else "0" for x in (d[:,1:]>=d[:,:-1]).flat),2)
def distance(a,b):return(a^b).bit_count()
def unique(folder,name):
    folder.mkdir(parents=True,exist_ok=True);out=folder/name;n=2
    while out.exists():out=folder/f"{Path(name).stem}_{n}{Path(name).suffix}";n+=1
    return out
def main():
    candidates=list(csv.DictReader((ROOT/"added_images_manifest.csv").open(encoding="utf-8")))
    shutil.copy2(ROOT/"added_images_manifest.csv",ROOT/"candidate_images_manifest.csv")
    existing=[]
    for path in (ROOT/"clean").glob("*/*"):
        img=cv2.imread(str(path))
        if img is not None:
            ah,dh=hashes(img);existing.append((ah,dh,path))
    accepted=[]; log=[]
    for row in candidates:
        source=ROOT/row["file_name"];label=row["class"];img=cv2.imread(str(source))
        if img is None or min(img.shape[:2])<64:
            category="_removed/unreadable";reason="incoming_unreadable_or_tiny"
        elif source.name in REJECT.get(label,set()):
            category="_removed/product_or_background";reason="visual_review_product_not_closeup"
        else:
            ah,dh=hashes(img);match=next((path for eah,edh,path in existing if min(distance(ah,eah),distance(dh,edh))<=5),None)
            if match:
                category="_removed/near_duplicate";reason=f"near_duplicate_of_{match.name}"
            else:
                target=unique(ROOT/"clean"/label,source.name);shutil.move(str(source),str(target));row["file_name"]=str(target.relative_to(ROOT));accepted.append(row);existing.append((ah,dh,target));log.append({"file":str(source),"class":label,"decision":"accepted","reason":"visual_review_open_licence_pattern","target":str(target)});continue
        target=unique(ROOT/category/label,source.name);shutil.move(str(source),str(target));log.append({"file":str(source),"class":label,"decision":"removed","reason":reason,"target":str(target)})
    fields=["file_name","class","source_url","file_page","licence","author","date_downloaded"]
    with (ROOT/"added_images_manifest.csv").open("w",newline="",encoding="utf-8") as f: writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(accepted)
    with (ROOT/"incoming_review_log.csv").open("w",newline="",encoding="utf-8") as f: writer=csv.DictWriter(f,fieldnames=["file","class","decision","reason","target"]);writer.writeheader();writer.writerows(log)
    print(f"Accepted {len(accepted)} of {len(candidates)} candidates.")
if __name__=="__main__":main()
