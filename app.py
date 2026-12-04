import streamlit as st
st.set_page_config(page_title="INTERIOR DECOR",page_icon="🏠",layout="wide")
import views, admin
from services import sheets
show=st.sidebar.toggle("💬 AI chat panel",value=True)
nav=st.navigation([st.Page(views.home,title="Home",default=True),st.Page(views.catalogue_page,title="Design Catalogue",url_path="catalogue"),
 st.Page(views.general,title="General Inquiry",url_path="inquiry"),st.Page(views.design,title="Design Inquiry",url_path="design-inquiry"),
 st.Page(views.appointment,title="Book Appointment",url_path="appointment"),st.Page(views.contact,title="Contact & Privacy",url_path="contact"),
 st.Page(views.assistant,title="AI Assistant",url_path="assistant"),st.Page(admin.page,title="Admin Login",url_path="admin"),
 st.Page(views.estimator,title="Cost Estimator",url_path="estimator")])
panel=show and nav.url_path!="assistant"
css='''<style>
.stApp{background:#faf6ee}h1,h2,h3{font-family:Georgia}
[data-testid='stMain'] label p,[data-testid='stMain'] [data-testid='stWidgetLabel'] p{color:#2b2b2b!important}
[data-testid='stMain'] input,[data-testid='stMain'] textarea,[data-testid='stMain'] [data-baseweb='select']>div{background:#fff!important;color:#2b2b2b!important}
.stButton>button,.stFormSubmitButton>button{background:#2b2b2b;color:#c9a96e;border:0}
'''
if panel: css+='''.st-key-chatpanel{position:fixed;top:3.6rem;right:0;width:420px;height:calc(100vh - 3.6rem);background:#fff;border-left:3px solid #c9a96e;padding:14px;z-index:999;overflow-y:auto}
[data-testid='stMainBlockContainer']{padding-right:450px!important}
@media(max-width:1000px){.st-key-chatpanel{position:static;width:auto;height:auto}[data-testid='stMainBlockContainer']{padding-right:1rem!important}}'''
st.markdown(css+"</style>",unsafe_allow_html=True)
st.sidebar.markdown("### INTERIOR DECOR\n*Designing Spaces. Defining Lifestyles.*")
nav.run()
if panel: views.chat_panel()
with st.sidebar.expander("System status"):
    for k in("GEMINI_API_KEY","GMAIL_APP_PASSWORD","UNSPLASH_ACCESS_KEY"):
        v=str(st.secrets.get(k,""));st.write(k,"✅ set" if v and "YOUR" not in v else "❌ missing")
    st.write("Storage:",sheets.backend());st.caption(sheets.backend_note())
    if st.session_state.get("img_err"): st.caption("Last image error: "+st.session_state["img_err"])
