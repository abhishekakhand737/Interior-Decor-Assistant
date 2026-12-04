import re, streamlit as st
from services import catalogue, sheets
BIZ=("INTERIOR DECOR - interior design & decoration, Nagpur, Maharashtra, India. Residential and commercial. Process: consultation, design & quotation, execution, handover. "
"Customers can use the General Inquiry, Design Inquiry (with design codes), Book Appointment pages and the Cost Estimator (indicative only). Currency INR.")
def context(q):
    d=catalogue.active();w=[x for x in re.findall(r"\w+",q.lower()) if len(x)>3]
    hit=d[d.apply(lambda r:any(x in (r['name']+r.category+r.style).lower() for x in w) or r.code in q.upper(),axis=1)].head(10)
    if hit.empty: hit=d.groupby("category").head(1).head(12)
    return "\n".join(f"{r.code}: {r['name']} ({r.category}, {r.style}); materials: {r.materials}; cost: {r.cost_min or 'n/a'}-{r.cost_max or 'n/a'}" for _,r in hit.iterrows())
@st.cache_resource
def _client(key):
    from google import genai
    return genai.Client(api_key=key)
def ask(q,history=None):
    key=str(st.secrets.get("GEMINI_API_KEY","")).strip()
    if not key or "YOUR" in key: return "Gemini API key is not set. Add GEMINI_API_KEY in secrets (.streamlit/secrets.toml, or Streamlit Cloud > Settings > Secrets)."
    sysmsg=("You are a friendly expert interior design consultant for this business: "+BIZ+" Reply in the user's language (English/Hindi/Hinglish), helpful and concise, with short bullet points when useful. "
    "For design codes and prices use ONLY the CATALOGUE context; never invent codes, prices, reviews or completed projects. If price is n/a, say final price comes after consultation and point to the Cost Estimator. "
    "You may give general design advice (layouts, materials, styles, colours). Appointments are never confirmed without admin approval. Offer human consultation; ask consent before creating an inquiry.")
    hist="\n".join(f"{r}: {t}" for r,t in (history or [])[-6:])
    try:
        base=dict(contents=f"CATALOGUE:\n{context(q)}\n\nCHAT SO FAR:\n{hist}\n\nCUSTOMER: {q}",config={"system_instruction":sysmsg})
        models=[str(st.secrets.get("GEMINI_MODEL","")).strip() or "gemini-3.5-flash-lite","gemini-3.5-flash-lite","gemini-flash-latest","gemini-flash-lite-latest"]
        r=None;last=None
        for m in dict.fromkeys(models):
            try: r=_client(key).models.generate_content(model=m,**base);break
            except RuntimeError: _client.clear();r=_client(key).models.generate_content(model=m,**base);break
            except Exception as e:
                last=e
                if "404" in str(e) or "NOT_FOUND" in str(e): continue
                raise
        if r is None: raise last
        a=r.text or "Sorry, I could not generate an answer. Please try again."
    except Exception as e: return f"Assistant error - {type(e).__name__}: {str(e)[:250]}"
    try: sheets.add("Chat_Logs",{"Question":q[:500],"Answer":a[:1500]})
    except Exception: pass
    return a
