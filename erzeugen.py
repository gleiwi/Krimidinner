"""Erzeugt audio_01.mp3 bis audio_08.mp3 neu mit ElevenLabs. Zeigt bewusst KEINE Spieltexte an (spoilerfrei).
  python erzeugen.py --stimmen          Stimmen deines Kontos mit voice_id auflisten (verbraucht kein Guthaben)
  python erzeugen.py PFAD_ZUR_WEBAPP    Aufnahmen erzeugen; fragt vorher nach
  Zusatz: --nur 01,02   nur einzelne Beitraege"""
import argparse,getpass,json,os,shutil,sys,urllib.request,urllib.error
HIER=os.path.dirname(os.path.abspath(__file__)); API=os.environ.get("ELEVENLABS_URL","https://api.elevenlabs.io")
def schluessel(): return os.environ.get("ELEVENLABS_API_KEY") or getpass.getpass("ElevenLabs-API-Schluessel (Eingabe bleibt unsichtbar): ").strip()
def ruf(pfad,key,daten=None):
    r=urllib.request.Request(API+pfad,data=json.dumps(daten).encode() if daten else None,headers={"xi-api-key":key,"Content-Type":"application/json"})
    try: return urllib.request.urlopen(r,timeout=180).read()
    except urllib.error.HTTPError as e: sys.exit(f"ElevenLabs meldet Fehler {e.code}: {e.read()[:200].decode('utf8','replace')}")
    except urllib.error.URLError as e: sys.exit(f"ElevenLabs nicht erreichbar: {e.reason}")
def main():
    p=argparse.ArgumentParser(); p.add_argument("webapp",nargs="?"); p.add_argument("--stimmen",action="store_true"); p.add_argument("--nur"); a=p.parse_args()
    if a.stimmen:
        for v in json.loads(ruf("/v1/voices",schluessel()))["voices"]: print(v["voice_id"],"|",v["name"],"|",", ".join(str(x) for x in (v.get("labels") or {}).values()))
        return
    if not a.webapp or not os.path.isfile(os.path.join(a.webapp,"data.js")): sys.exit("Bitte den Ordner der Web-App angeben (der mit data.js).")
    src=open(os.path.join(a.webapp,"data.js"),encoding="utf8").read(); beitr=json.loads(src[src.index("{"):src.rindex("}")+1])["audio"]
    if a.nur: beitr=[b for b in beitr if b["id"] in a.nur.split(",")]
    cfg=json.load(open(os.path.join(HIER,"sprecher.json"),encoding="utf-8-sig"))
    fehlt=sorted({b["speaker"] for b in beitr if not cfg[b["speaker"]]["voice_id"]})
    if fehlt: sys.exit("In sprecher.json fehlt die voice_id fuer: "+", ".join(fehlt))
    import mix
    z=sum(len(b["text"]) for b in beitr); print(f"{len(beitr)} Aufnahmen, zusammen {z} Zeichen. Das verbraucht Guthaben auf deinem ElevenLabs-Konto.")
    if input("Zum Starten JA eingeben: ").strip()!="JA": sys.exit("Abgebrochen, nichts verbraucht.")
    key=schluessel(); roh=os.path.join(HIER,"roh"); alt=os.path.join(HIER,"sicherung"); ziel=os.path.join(a.webapp,"audio")
    for d in(roh,alt,ziel): os.makedirs(d,exist_ok=True)
    for b in beitr:
        c=dict(cfg[b["speaker"]]); vid=c.pop("voice_id"); q=os.path.join(roh,b["id"]+".mp3"); name=f"audio_{b['id']}.mp3"; z=os.path.join(ziel,name)
        d=ruf(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",key,{"text":b["text"],"model_id":cfg["modell"],"voice_settings":c})
        open(q,"wb").write(d)
        if os.path.exists(z) and not os.path.exists(os.path.join(alt,name)): shutil.copy2(z,os.path.join(alt,name))
        mix.mische(b["id"],q,z,b["text"])
    print("Fertig. Die bisherigen Aufnahmen liegen im Ordner sicherung.")
main()
