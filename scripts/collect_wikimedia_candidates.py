"""Stage openly licensed Wikimedia Commons candidates for manual batik review."""
from __future__ import annotations
import csv
from datetime import date
from pathlib import Path
import re
import time
import requests

ROOT=Path(r"D:\BI\pcvkdataset_clean")
INCOMING=ROOT/"_incoming"/"wikimedia_commons"
QUERIES={"parang":"batik parang","kawung":"batik kawung","megamendung":"batik megamendung","cendrawasih":"batik cendrawasih","ceplok":"batik ceplok"}
ALLOWED=("public domain","cc0","cc by","cc-by","cc by-sa","cc-by-sa")
HEADERS={"User-Agent":"BatikLensCoursework/1.0 (educational dataset curation)"}
MAX_PER_CLASS=5

def allowed(value): return any(item in value.lower() for item in ALLOWED)
def safe_name(value): return re.sub(r"[^A-Za-z0-9._-]+","_",value).strip("_")
def main():
    rows=[]; seen=set()
    for label,query in QUERIES.items():
        params={"action":"query","generator":"search","gsrsearch":query,"gsrnamespace":6,"gsrlimit":50,"prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":1024,"format":"json"}
        response=requests.get("https://commons.wikimedia.org/w/api.php",params=params,headers=HEADERS,timeout=45); response.raise_for_status()
        staged=0
        for page in response.json().get("query",{}).get("pages",{}).values():
            info=page.get("imageinfo",[{}])[0]; url=info.get("url",""); metadata=info.get("extmetadata",{})
            licence=metadata.get("LicenseShortName",{}).get("value",""); title=page.get("title","")
            if not url.lower().split("?")[0].endswith((".jpg",".jpeg",".png")) or not allowed(licence) or url in seen: continue
            # Require the class name or a known form in title; this avoids generic unrelated batik hits.
            if "batik" not in title.lower() or (label not in title.lower() and not (label=="megamendung" and "mega mendung" in title.lower())): continue
            seen.add(url); folder=INCOMING/label; folder.mkdir(parents=True,exist_ok=True)
            suffix=Path(url.split("?")[0]).suffix.lower(); filename=f"commons_{page['pageid']}_{safe_name(title.replace('File:',''))[:80]}{suffix}"; target=folder/filename
            if not target.exists():
                download_url=info.get("thumburl",url).split("?")[0]
                for attempt in range(3):
                    download=requests.get(download_url,headers=HEADERS,timeout=30)
                    if download.status_code != 429: break
                    time.sleep(3 * (attempt + 1))
                if not download.ok:
                    print(f"Skipped {title}: HTTP {download.status_code}")
                    continue
                target.write_bytes(download.content)
            rows.append({"file_name":str(target.relative_to(ROOT)),"class":label,"source_url":url,"file_page":"https://commons.wikimedia.org/wiki/"+title.replace(" ","_"),"licence":licence,"author":metadata.get("Artist",{}).get("value","").replace("<br />"," "),"date_downloaded":date.today().isoformat()})
            staged += 1
            if staged >= MAX_PER_CLASS: break
            time.sleep(.5)
    manifest=ROOT/"added_images_manifest.csv"
    with manifest.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.DictWriter(handle,fieldnames=["file_name","class","source_url","file_page","licence","author","date_downloaded"]);writer.writeheader();writer.writerows(rows)
    print(f"Staged {len(rows)} candidates in {INCOMING}")
if __name__=="__main__":main()
