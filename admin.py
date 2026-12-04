import time, bcrypt, streamlit as st, pandas as pd
from services import sheets, email_service as em
TTL=1800
def login_ui():
    users=sheets.rows("Admin_Users")
    if users.empty:
        st.subheader("First-time setup: create Super Admin")
        with st.form("s"):
            u=st.text_input("Username");e=st.text_input("Email");p=st.text_input("Password (min 10 chars)",type="password")
            if st.form_submit_button("Create") and u and len(p)>=10:
                sheets.add("Admin_Users",{"Username":u,"Email":e,"Hash":bcrypt.hashpw(p.encode(),bcrypt.gensalt()).decode(),"Role":"super_admin"},"ADM");st.success("Created. Please log in.");st.rerun()
        return
    st.session_state.setdefault("fails",0)
    if st.session_state.fails>=5: st.error("Too many failed attempts. Reload later.");return
    with st.form("l"):
        u=st.text_input("Username");p=st.text_input("Password",type="password")
        if st.form_submit_button("Login"):
            r=users[users.Username==u]
            if len(r) and bcrypt.checkpw(p.encode(),r.iloc[0].Hash.encode()):
                st.session_state.admin=dict(user=u,role=r.iloc[0].Role,t=time.time());st.session_state.fails=0;sheets.log(u,"login");st.rerun()
            else: st.session_state.fails+=1;st.error("Invalid credentials.")
def page():
    st.title("Admin")
    a=st.session_state.get("admin")
    if a and time.time()-a["t"]>TTL: st.session_state.pop("admin");a=None;st.warning("Session expired.")
    if not a: return login_ui()
    a["t"]=time.time();role=a["role"]
    st.caption(f"Logged in as {a['user']} ({role})")
    if st.button("Logout"): st.session_state.pop("admin");st.rerun()
    g=sheets.rows("General_Inquiries");d=sheets.rows("Design_Inquiries");ap=sheets.rows("Appointments")
    c=st.columns(5);c[0].metric("Total",len(g)+len(d));c[1].metric("New",int((g.Status=="New").sum()+(d.Status=="New").sum()));c[2].metric("General",len(g));c[3].metric("Design",len(d));c[4].metric("Appt requests",int((ap.Status=="Requested").sum()))
    if len(g)+len(d): st.bar_chart(pd.concat([g.Status,d.Status]).value_counts())
    T=st.tabs(["General","Design","Appointments","Pricing","Logs","Export","Users"])
    for tab,df,sh in ((T[0],g,"General_Inquiries"),(T[1],d,"Design_Inquiries")):
        with tab:
            q=st.text_input("Search",key=sh)
            v=df[df.apply(lambda r:q.lower() in " ".join(r.astype(str)).lower(),axis=1)] if q else df
            st.dataframe(v,hide_index=True)
            if len(df):
                i=st.selectbox("Inquiry",df.ID,key="i"+sh);s=st.selectbox("Status",["New","Contacted","Quoted","Converted","Closed"],key="s"+sh);n=st.text_input("Internal note / assignee",key="n"+sh)
                if st.button("Save",key="b"+sh): sheets.update(sh,i,{"Status":s,"Notes":n});sheets.log(a["user"],f"{sh} {i}->{s}");st.success("Saved to Google Sheets.");st.rerun()
    with T[2]:
        st.dataframe(ap,hide_index=True)
        if len(ap):
            i=st.selectbox("Appointment",ap.ID);s=st.selectbox("Set status",["Approved","Rejected","Rescheduled","Cancelled","Completed"])
            if st.button("Update appointment"):
                sheets.update("Appointments",i,{"Status":s});sheets.log(a["user"],f"appt {i}->{s}")
                if s=="Approved":
                    r=ap[ap.ID==i].iloc[0];ok,err=em.send(r.Email,"Appointment confirmed - INTERIOR DECOR","Appointment Confirmed",f"<p>{r.Type} on {r.Date} at {r.Time}.</p>");st.info("Customer emailed." if ok else f"Saved, but email failed: {err[:100]}")
                st.rerun()
    with T[3]:
        st.caption("Enter your own rates (Applies_To: Residential / Commercial / All).")
        if st.button("Load SAMPLE demo rates (placeholders - replace with your real rates)") and role in("super_admin","manager"):
            dm=[("Furniture",200,350),("Modular Kitchen",120,250),("Wardrobes",100,200),("Materials",150,300),("Electrical",40,80),("False Ceiling",60,120),("Painting",25,50),("Labour",80,150),("Installation",30,60),("Other Charges",20,40)]
            sheets.replace("Pricing",pd.DataFrame([{"ID":i+1,"Created":sheets.now(),"Component":c,"Min_Per_Sqft":lo,"Max_Per_Sqft":hi,"Applies_To":"All"} for i,(c,lo,hi) in enumerate(dm)]));st.rerun()
        p=sheets.rows("Pricing");e=st.data_editor(p[["Component","Min_Per_Sqft","Max_Per_Sqft","Applies_To"]],num_rows="dynamic")
        if st.button("Save pricing") and role in("super_admin","manager"): e["ID"]=range(1,len(e)+1);e["Created"]=sheets.now();sheets.replace("Pricing",e[["ID","Created","Component","Min_Per_Sqft","Max_Per_Sqft","Applies_To"]]);sheets.log(a["user"],"pricing updated");st.success("Saved.")
    with T[4]: st.dataframe(sheets.rows("Email_Logs"));st.dataframe(sheets.rows("Admin_Logs"))
    with T[5]:
        for n,df in(("general",g),("design",d),("appointments",ap)): st.download_button(f"Download {n}.csv",df.to_csv(index=False),f"{n}.csv")
    with T[6]:
        if role!="super_admin": st.info("Super admin only.")
        else:
            with st.form("nu"):
                u=st.text_input("New username");em_=st.text_input("Email");p=st.text_input("Password",type="password");r=st.selectbox("Role",["manager","staff"])
                if st.form_submit_button("Create user") and u and len(p)>=10: sheets.add("Admin_Users",{"Username":u,"Email":em_,"Hash":bcrypt.hashpw(p.encode(),bcrypt.gensalt()).decode(),"Role":r},"ADM");st.success("User created.")
