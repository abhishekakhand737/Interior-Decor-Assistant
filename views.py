import re, streamlit as st, pandas as pd
from services import sheets, catalogue, email_service as em, gemini_service as gs
MOB=re.compile(r"^[6-9]\d{9}$");EML=re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
STYLES=["Modern","Minimalist","Luxury Contemporary","Scandinavian","Japandi","Industrial","Traditional Indian","Contemporary Indian","Classic","Bohemian","Mid-Century Modern","Rustic","Mediterranean","Art Deco","Transitional"]
def head(t,s=""): st.markdown(f"<h1 style='font-family:Georgia;color:#2b2b2b'>{t}</h1><p style='color:#8a6d3b'>{s}</p>",unsafe_allow_html=True)
def check(name,mob,mail,consent):
    e=[]
    if len(name.strip())<2:e.append("Enter your name.")
    if not MOB.match(mob):e.append("Enter a valid 10-digit Indian mobile number.")
    if not EML.match(mail):e.append("Enter a valid email.")
    if not consent:e.append("Please give consent to be contacted.")
    return e
def finish(sheet,rec,prefix,sub,mail):
    where="Google Sheets" if sheets.backend()=="sheets" else "CSV database"
    try:
        if sheets.dup(sheet,rec["Mobile"],rec["Message"]): st.warning("This inquiry was already submitted.");return
        i=sheets.add(sheet,rec,prefix)
        try:
            if not sheets.rows("Customers").Email.eq(mail).any(): sheets.add("Customers",{"Name":rec["Name"],"Mobile":rec["Mobile"],"Email":mail},"CUS")
        except Exception: pass
    except Exception as ex:
        i=sheets.local_save(sheet,rec,prefix);where="a local file (Google Sheets not reachable)"
        st.warning(f"Google Sheets error: {type(ex).__name__}: {ex}")
    st.success(f"Saved to {where}. Your reference ID is **{i}**.")
    body="".join(f"<p><b>{k}:</b> {v}</p>" for k,v in rec.items())
    try: (a,ae),(c,ce)=em.notify(f"New {sub} {i}",f"{sub} {i}",body,mail)
    except Exception as ex: a=c=False;ae=ce=f"{type(ex).__name__}: {ex}"
    st.info("Admin notified by email." if a else f"Admin email NOT sent: {ae[:150]}")
    st.info("Confirmation email sent to you." if c else f"Confirmation email NOT sent: {ce[:150]}")
def home():
    from services import images
    ph=images.photos("luxury modern living room interior",5)
    if ph: st.image(ph[0][0],use_container_width=True);st.caption(f"Photo: {ph[0][1]} / Unsplash")
    head("INTERIOR DECOR","Designing Spaces. Defining Lifestyles.")
    st.write("Residential and commercial interior design in Nagpur, Maharashtra. Use the sidebar: Design Catalogue → Design Inquiry / Free Consultation.")
    d=catalogue.active()
    for seg in("Residential","Commercial"):
        st.subheader(f"{seg} Interiors");F={"Residential":["Modular Kitchen","Living Room","Master Bedroom","Wardrobe"],"Commercial":["Corporate Office","Restaurant","Retail Store","Clinic"]}[seg];cats=[c for c in F if (d.category==c).any()];cs=st.columns(4)
        for c,cat in zip(cs,cats):
            with c: images.show(d[d.category==cat].iloc[0].to_dict());st.markdown(f"**{cat}**")
    st.subheader("Our Process");st.write("1. Consultation → 2. Design & Quotation → 3. Execution → 4. Handover")
    st.subheader("Why Choose Us");st.write("End-to-end design, transparent indicative pricing, AI-assisted planning (see AI Assistant) and a cost estimator.")
def catalogue_page():
    from services import images
    head("Design Catalogue","Search by design code, category or style")
    d=catalogue.active();q=st.text_input("Search (e.g. MOK-001, kitchen, Japandi)");c1,c2,c3=st.columns(3)
    seg=c1.selectbox("Type",["All"]+sorted(d.segment.unique()));cat=c2.selectbox("Category",["All"]+sorted(d.category.unique()));sty=c3.selectbox("Style",["All"]+STYLES)
    if seg!="All":d=d[d.segment==seg]
    if cat!="All":d=d[d.category==cat]
    if sty!="All":d=d[d.style==sty]
    if q:d=d[d.apply(lambda r:q.lower() in " ".join(r.astype(str)).lower(),axis=1)]
    per=24;pages=max(1,-(-len(d)//per));pg=st.number_input(f"Page (1-{pages})",1,pages,1)
    st.caption(f"{len(d)} designs");st.session_state.setdefault("picked",[])
    sub=d.iloc[(pg-1)*per:pg*per]
    with st.spinner("Loading images..."):
        for qq in {images.query_for(c) for c in sub.category.unique()}: images.photos(qq)
    for i in range(0,len(sub),3):
        cols=st.columns(3)
        for c,(_,r) in zip(cols,sub.iloc[i:i+3].iterrows()):
            with c,st.container(border=True):
                images.show(r.to_dict());st.markdown(f"**{r.code}** · {r['name']}");st.caption(f"{r.category} · {r.style}")
                st.caption(f"₹{r.cost_min}–₹{r.cost_max}" if r.cost_min else "Price on request")
                with st.expander("Details & gallery"):
                    images.show(r.to_dict(),3);st.write(r.description);st.write(f"**Materials:** {r.materials}");st.write(f"**Features:** {r.features}")
                if st.button("Add to inquiry",key="p"+r.code):
                    if r.code not in st.session_state.picked: st.session_state.picked.append(r.code)
                    st.toast(f"{r.code} added. Open 'Design Inquiry' in the sidebar.")
    if st.session_state.picked: st.info("Selected: "+", ".join(st.session_state.picked))
def general():
    head("General Inquiry")
    with st.form("g"):
        n=st.text_input("Full Name");m=st.text_input("Mobile");e=st.text_input("Email");ci=st.text_input("City","Nagpur")
        seg=st.radio("Type",["Residential","Commercial"],horizontal=True);pt=st.text_input("Property Type (e.g. 2 BHK, Office)");sv=st.text_input("Service Required")
        ar=st.number_input("Area (sq ft)",0,100000);bu=st.text_input("Budget (₹)");co=st.selectbox("Preferred Contact",["Phone","WhatsApp","Email"]);ms=st.text_area("Message");cn=st.checkbox("I consent to be contacted and my data stored for this inquiry.")
        if st.form_submit_button("Submit Inquiry"):
            er=check(n,m,e,cn)
            if er: [st.error(x) for x in er]
            else: finish("General_Inquiries",dict(Name=n,Mobile=m,Email=e,City=ci,Property=pt,Segment=seg,Service=sv,Area=ar,Budget=bu,Contact=co,Message=ms,Status="New"),"GEN","General Inquiry",e)
def design():
    head("Design-Specific Inquiry")
    with st.form("d"):
        n=st.text_input("Customer Name");m=st.text_input("Mobile");e=st.text_input("Email");pt=st.text_input("Property Type");ar=st.number_input("Area (sq ft)",0,100000)
        codes=st.text_input("Design Code(s), comma separated (e.g. MOK-001, LIV-002)",value=", ".join(st.session_state.get("picked",[])));bu=st.text_input("Budget (₹)");cu=st.text_area("Customization Requirements");ms=st.text_area("Message");cn=st.checkbox("I consent to be contacted and my data stored for this inquiry.")
        if st.form_submit_button("Submit Inquiry"):
            er=check(n,m,e,cn);cl=[c.strip().upper() for c in codes.split(",") if c.strip()]
            bad=[c for c in cl if not catalogue.by_code(c)]
            if not cl:er.append("Enter at least one design code.")
            if bad:er.append(f"Unknown design code(s): {', '.join(bad)}")
            if er: [st.error(x) for x in er]
            else:
                names="; ".join(f"{c} ({catalogue.by_code(c)['name']})" for c in cl)
                finish("Design_Inquiries",dict(Name=n,Mobile=m,Email=e,Property=pt,Area=ar,Codes=names,Budget=bu,Customization=cu,Message=ms or cu,Status="New"),"DES","Design Inquiry",e)
def appointment():
    head("Book an Appointment","Requests are confirmed only after admin approval")
    with st.form("a"):
        n=st.text_input("Name");m=st.text_input("Mobile");e=st.text_input("Email");ty=st.selectbox("Type",["Online consultation","Office consultation","Site visit"])
        d=st.date_input("Preferred date");t=st.time_input("Preferred time");lo=st.text_input("Address / meeting preference");ms=st.text_area("Message");cn=st.checkbox("I consent to be contacted.")
        if st.form_submit_button("Request Appointment"):
            er=check(n,m,e,cn)
            if er: [st.error(x) for x in er]
            else: finish("Appointments",dict(Name=n,Mobile=m,Email=e,Type=ty,Date=d,Time=t,Location=lo,Message=ms or ty,Status="Requested"),"APT","Appointment Request",e)
def estimator():
    head("Cost Estimator","Indicative only · subject to site inspection and final approval")
    try:p=sheets.rows("Pricing");s=sheets.rows("Business_Settings")
    except Exception as ex: st.error(f"Pricing unavailable - Google Sheets error: {type(ex).__name__}: {ex}");return
    if p.empty: st.info("Rates are not configured yet. Admin: open Admin Login > Pricing and add rates (or load the sample rates).");return
    seg=st.radio("Type",["Residential","Commercial"],horizontal=True);ar=st.number_input("Area (sq ft)",50,100000,1000)
    q=st.selectbox("Material quality",["Basic","Standard","Premium"]);mult=s[s.Key==f"mult_{q}"].Value
    k=float(mult.iloc[0]) if len(mult) else 1.0
    p=p[p.Applies_To.isin([seg,"All"])].copy();p["Min"]=p.Min_Per_Sqft.astype(float)*ar*k;p["Max"]=p.Max_Per_Sqft.astype(float)*ar*k
    t=p[["Component","Min","Max"]];st.dataframe(t,hide_index=True);lo,hi=t.Min.sum(),t.Max.sum()
    st.metric("Estimated range",f"₹{lo:,.0f} – ₹{hi:,.0f}")
    st.download_button("Download quotation request summary",f"INTERIOR DECOR - Indicative estimate\n{seg}, {ar} sq ft, {q}\n{t.to_string(index=False)}\nTotal: Rs {lo:,.0f} - Rs {hi:,.0f}\nSubject to site inspection and final approval.","estimate.txt")
def assistant():
    from services import images
    head("AI Interior Design Assistant","English · हिंदी · Hinglish")
    t=st.selectbox("Topic",["General","Kitchen","Living Room","Bedroom","Wardrobe","Bathroom","Pooja Room","Balcony","Office","Commercial Spaces","Materials","Cost Estimation","General Inquiry"])
    st.session_state.setdefault("wchat",[])
    for r,x in st.session_state.wchat: st.chat_message(r).write(x)
    if q:=st.chat_input("Ask about designs, materials, or a design code"):
        h=list(st.session_state.wchat);st.chat_message("user").write(q)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."): a=gs.ask(f"[Topic: {t}] {q}",h)
            st.write(a)
        st.session_state.wchat+=[("user",q),("assistant",a)]
        for code in dict.fromkeys(re.findall(r"[A-Z0-9]{3}-\d{3}",q.upper())):
            r=catalogue.by_code(code)
            if r:
                with st.container(border=True): images.show(r);st.markdown(f"**{r['code']}** · {r['name']}");st.write(r["description"])
            else: st.warning(f"{code} is not a valid design code.")
def contact():
    head("Contact Us");st.write("INTERIOR DECOR · Nagpur, Maharashtra, India");st.write("Use the Inquiry or Appointment pages and we'll reach out.")
    with st.expander("Privacy"):st.write("We store the details you submit only to respond to your request. Contact us to request deletion.")

def chat_panel():
    with st.container(key="chatpanel"):
        st.markdown("#### 💬 AI Interior Assistant");st.caption("English · हिंदी · Hinglish")
        st.session_state.setdefault("wchat",[])
        box=st.container(height=440)
        with st.form("wc",clear_on_submit=True):
            q=st.text_area("Your question",height=90,placeholder="e.g. 2 BHK ke liye modular kitchen ideas? / MOK-001 details");go=st.form_submit_button("Send")
        if go and q.strip():
            h=list(st.session_state.wchat)
            with st.spinner("Thinking..."): a=gs.ask(q,h)
            st.session_state.wchat+=[("user",q),("assistant",a)]
        with box:
            if not st.session_state.wchat: st.info("Namaste! Ask about designs, materials, styles or costs.")
            for r,t in st.session_state.wchat: st.chat_message(r).write(t)
