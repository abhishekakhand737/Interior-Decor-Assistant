import json, urllib.request, urllib.parse, streamlit as st
RULES=[("walk-in","wardrobe closet interior design"),("wardrobe","wardrobe closet interior design"),("kitchen","modern kitchen interior design"),("living","living room interior design"),
("bedroom","bedroom interior design"),("dining","dining room interior design"),("bathroom","bathroom interior design"),("pooja","indian home temple pooja room"),
("balcony","balcony interior design"),("home office","home office interior design"),("study","study room interior design"),("ceiling","false ceiling design interior"),
("tv unit","tv unit living room interior"),("foyer","entryway foyer interior design"),("space-saving","space saving furniture small apartment"),
("studio","studio apartment interior"),("complete home","home interior design"),("bhk","apartment interior design"),("duplex","duplex home interior"),
("penthouse","luxury penthouse interior"),("villa","luxury villa interior"),("bungalow","bungalow house interior"),("renovation","home renovation interior"),
("corporate","corporate office interior design"),("startup","startup office interior"),("reception","office reception area interior"),("conference","conference room interior"),
("office","office interior design"),("retail","retail store interior design"),("showroom","showroom interior design"),("restaurant","restaurant interior design"),
("cafe","cafe interior design"),("hospitality","hotel lobby interior"),("hotel","hotel room interior design"),("salon","hair salon interior design"),("spa","spa interior design"),
("health","healthcare clinic interior"),("clinic","clinic interior design"),("education","classroom interior design"),("training","training room interior"),("workspace","coworking space interior")]
def query_for(cat):
    c=cat.lower()
    for k,q in RULES:
        if k in c: return q
    return cat+" interior design"
@st.cache_data(ttl=86400,show_spinner=False)
def _fetch(query,n=30):
    key=str(st.secrets.get("UNSPLASH_ACCESS_KEY","")).strip()
    if not key or "YOUR" in key: raise RuntimeError("UNSPLASH_ACCESS_KEY not set")
    u="https://api.unsplash.com/search/photos?"+urllib.parse.urlencode({"query":query,"per_page":n,"orientation":"landscape","client_id":key})
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"Accept-Version":"v1"}),timeout=12))
    r=[(p["urls"]["regular"],p["user"]["name"],p["links"]["html"]) for p in d["results"]]
    if not r: raise RuntimeError("no photos for "+query)
    return r   # exceptions are NOT cached, so a failed call is retried next time
def photos(query,n=30):
    try: return _fetch(query,n)
    except Exception as e: st.session_state["img_err"]=f"{type(e).__name__}: {e}";return []
def for_design(r,count=1):
    if r.get("image_url"): return [(r["image_url"],"","")]
    ph=photos(query_for(r["category"]))
    if not ph: return []
    i=int(r["code"].split("-")[1])+sum(map(ord,r["category"]))
    return [ph[(i+j)%len(ph)] for j in range(count)]
def show(r,count=1):
    ims=for_design(r,count)
    if not ims:
        st.markdown(f"<div style='height:170px;background:linear-gradient(135deg,#e8dcc4,#c9a96e);display:flex;align-items:center;justify-content:center;color:#2b2b2b;font-family:Georgia;border-radius:8px'>{r['category']}</div>",unsafe_allow_html=True);return
    if len(ims)==1:
        u,a,l=ims[0];st.image(u,use_container_width=True)
        if a: st.caption(f"Photo: [{a}]({l}) / Unsplash")
        return
    for c,(u,a,l) in zip(st.columns(len(ims)),ims):
        c.image(u,use_container_width=True)
        if a: c.caption(f"Photo: [{a}]({l}) / Unsplash")
