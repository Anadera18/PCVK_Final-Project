"""Apply visual-review decisions to the copied working dataset only."""
from __future__ import annotations
import csv, shutil
from pathlib import Path
ROOT=Path(r"D:\BI\pcvkdataset_clean")
REMOVE={
"parang":{"38.jpg","39.jpg","42.jpg","43.jpg","44.jpg","45.jpg","50.jpg"},
"kawung":{"10.jpg","15.jpg","20.jpg","28.jpg","43.jpg","50.jpg"},
"megamendung":{"40.jpg","41.jpg","43.jpg"},
"cendrawasih":{"14.jpg","21.jpg","22.jpg","23.jpg","25.jpg","26.jpg","27.jpg","28.jpg","29.jpg","30.jpg","31.jpg","32.jpg","34.jpg","37.jpg","39.jpg","40.jpg","41.jpg","42.jpg","43.jpg","45.jpg","50.jpg","8.jpg","9.jpg"},
"ceplok":{"12.jpg","21.jpg","22.jpg","23.jpg","26.jpg","30.jpg","31.jpg","32.jpg","36.jpg","39.jpg","41.jpg","43.jpg","45.jpg","47.jpg","48.jpg","8.jpg"}}
MISLABELLED={
"parang":{"29.jpg","33.jpg","34.jpg","40.jpg","41.jpg"},
"kawung":{"18.jpg","21.jpg","23.jpg","32.jpg","33.jpg","38.jpg","39.jpg","40.jpg","45.jpg"},
"megamendung":{"36.jpg","37.jpg","38.jpg","47.jpg"},
"cendrawasih":{"33.jpg","48.jpg","49.jpg"},
"ceplok":{"14.jpg","18.jpg","19.jpg","20.jpg","24.jpg","25.jpg","29.jpg","33.jpg","35.jpg","38.jpg","40.jpg","44.jpg","6.jpg","7.jpg"}}
DEMOTE={"cendrawasih":{"43.jpg","50.jpg"},"ceplok":{"21.jpg","26.jpg","31.jpg"},"kawung":{"44.jpg"}}
def target(folder,name):
    folder.mkdir(parents=True,exist_ok=True); out=folder/name; n=2
    while out.exists():out=folder/f"{Path(name).stem}_{n}{Path(name).suffix}";n+=1
    return out
def move(source,category,label,reason,log):
    if not source.exists():return
    out=target(ROOT/category/label,source.name);shutil.move(str(source),str(out));log.append({"source":str(source),"class":label,"decision":category,"reason":reason,"target":str(out)})
def main():
    log=[]
    for label in sorted(REMOVE):
        for source in sorted((ROOT/"_review"/"possible_person"/label).glob("*")):
            if source.name in REMOVE[label]:move(source,"_removed/person_or_product",label,"visual_review_person_product_or_collage",log)
            elif source.name in MISLABELLED[label]:move(source,"_review/mislabelled",label,"visual_review_label_ambiguous_or_incorrect",log)
            else:move(source,"clean",label,"visual_review_valid_pattern_closeup",log)
        for source in sorted((ROOT/"clean"/label).glob("*")):
            if source.name in DEMOTE.get(label,set()):move(source,"_removed/person_or_product",label,"visual_review_false_negative_product_or_person",log)
    with (ROOT/"visual_review_log.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=["source","class","decision","reason","target"]);writer.writeheader();writer.writerows(log)
    print(f"Resolved {len(log)} review decisions.")
if __name__=="__main__":main()
