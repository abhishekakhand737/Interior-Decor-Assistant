import datetime as dt, os, gspread, pandas as pd, streamlit as st
from google.oauth2.service_account import Credentials
G="ID,Created,Data"
H={"General_Inquiries":"ID,Created,Name,Mobile,Email,City,Property,Segment,Service,Area,Budget,Contact,Message,Status,Assigned,Notes",
"Design_Inquiries":"ID,Created,Name,Mobile,Email,Property,Area,Codes,Budget,Customization,Message,Status,Assigned,Notes",
"Appointments":"ID,Created,Name,Mobile,Email,Type,Date,Time,Location,Message,Status",
"Customers":"ID,Created,Name,Mobile,Email",
"Pricing":"ID,Created,Component,Min_Per_Sqft,Max_Per_Sqft,Applies_To",
"Admin_Users":"ID,Created,Username,Email,Hash,Role",
"Admin_Logs":"ID,Created,User,Action",
"Email_Logs":"ID,Created,To,Subject,Status,Error",
"Chat_Logs":"ID,Created,Question,Answer",
"Business_Settings":"ID,Created,Key,Value"}
for n in "Inquiry_Designs Quotations Quotation_Items Projects Project_Updates Design_Catalogue_Metadata Materials Notifications".split(): H[n]=G
now=lambda: dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@st.cache_resource
def book():
    c=Credentials.from_service_account_info(dict(st.secrets["gcp_service_account"]),scopes=["https://www.googleapis.com/auth/spreadsheets"])
    b=gspread.authorize(c).open_by_key(st.secrets["SPREADSHEET_ID"])
    have={w.title for w in b.worksheets()}
    for n,h in H.items():
        if n not in have:
            w=b.add_worksheet(n,1000,len(h.split(",")));w.append_row(h.split(","))
    return b
@st.cache_resource
def _backend():
    try:
        if "gcp_service_account" not in st.secrets or not st.secrets.get("SPREADSHEET_ID"): return "csv","Google Sheets not configured - using CSV database"
        book();return "sheets",""
    except Exception as e: return "csv",f"Sheets failed ({type(e).__name__}: {e}) - using CSV database"
def backend(): return _backend()[0]
def backend_note(): return _backend()[1]
def _S(): return backend()=="sheets"
def ws(n): return book().worksheet(n)
def _p(n): os.makedirs("data/db",exist_ok=True);return f"data/db/{n}.csv"
def _read(n):
    p=_p(n);return pd.read_csv(p,dtype=str).fillna("") if os.path.exists(p) else pd.DataFrame(columns=H[n].split(","))
def rows(n):
    if not _S(): return _read(n)
    r=ws(n).get_all_records();return pd.DataFrame(r,dtype=str) if r else pd.DataFrame(columns=H[n].split(","))
def next_id(prefix,n):
    k=len(ws(n).col_values(1)) if _S() else len(_read(n))+1
    return f"{prefix}-{dt.date.today().year}-{k:06d}"
def add(n,d,prefix=None):
    d=dict(d);d["ID"]=next_id(prefix or n[:3].upper(),n);d["Created"]=now();cols=H[n].split(",");vals=[str(d.get(c,"")) for c in cols]
    if _S(): ws(n).append_row(vals,value_input_option="RAW")
    else: df=_read(n);df.loc[len(df)]=vals;df.to_csv(_p(n),index=False)
    return d["ID"]
def update(n,id_,ch):
    if _S():
        w=ws(n);cell=w.find(id_,in_column=1);hd=w.row_values(1)
        for k,v in ch.items(): w.update_cell(cell.row,hd.index(k)+1,str(v))
    else:
        df=_read(n)
        for k,v in ch.items(): df.loc[df.ID==id_,k]=str(v)
        df.to_csv(_p(n),index=False)
def replace(n,df):
    if _S():
        w=ws(n);w.clear();w.append_row(H[n].split(","))
        if len(df): w.append_rows(df.astype(str).values.tolist(),value_input_option="RAW")
    else: df.astype(str).to_csv(_p(n),index=False)
def dup(n,mobile,message):
    d=rows(n);return len(d)>0 and bool(((d.Mobile==mobile)&(d.Message==message)).any())
def log(user,action): add("Admin_Logs",{"User":user,"Action":action})
def local_save(n,d,prefix):
    d=dict(d);d["ID"]=f"{prefix}-{dt.date.today().year}-L{len(_read(n))+1:05d}";d["Created"]=now();df=_read(n);df.loc[len(df)]=[str(d.get(c,"")) for c in H[n].split(",")];df.to_csv(_p(n),index=False);return d["ID"]
