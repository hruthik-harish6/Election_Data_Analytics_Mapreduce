from pathlib import Path
from datetime import datetime
import html
import pandas as pd
import plotly.express as px
import streamlit as st
from mapreduce_engine import run_mapreduce
from data_routing import select_election_dataset
from exit_poll import (
    EXIT_POLL_PARTIES,
    summarize_exit_poll,
    validate_exit_poll_data,
)

ROOT=Path(__file__).parent
DEFAULT_DATA=ROOT/"data"/"karnataka_lok_sabha_2024.csv"
DK_IMG="https://media.assettype.com/barandbench%2F2023-10%2F9daaebf6-b604-4ef3-b0b0-7a3083bc312b%2F2.jpg"
HDK_IMG="https://jds.ind.in/imgs/downloads/kumaranna2.png"

st.set_page_config(page_title="Elections Data Analytics | MapReduce",page_icon="🗳️",layout="wide")
st.markdown('''<style>
.stApp {background:#0e1b34;color:#f4f7fb;}
[data-testid="stHeader"] {background:rgba(0,0,0,0);}
[data-testid="stSidebar"] {background:#132747;}
h1,h2,h3,p,label {color:#f4f7fb !important;}
.kicker {color:#d6b15e;font-size:12px;letter-spacing:2px;font-weight:700;}
.hero {padding:22px 26px;border:1px solid #385174;border-radius:18px;background:linear-gradient(120deg,#182e53,#203e68);margin-bottom:16px;}
.hero h1 {margin:4px 0 6px 0;font-size:32px;}
.hero p {color:#c7d3e3 !important;margin:0;}
.kpi {background:#172b50;border:1px solid #385174;border-radius:14px;padding:16px 18px;min-height:100px;}
.kpi .label {color:#c7d3e3;font-size:12px;letter-spacing:1px;}
.kpi .value {color:#d6b15e;font-size:28px;font-weight:800;margin-top:6px;}
.profile {display:flex;gap:12px;align-items:center;background:#1b3158;border:1px solid #425b7e;border-radius:12px;padding:10px;margin-top:8px;}
.profile img {width:64px;height:64px;object-fit:cover;border-radius:10px;border:1px solid #d6b15e;}
.profile .nm {font-weight:700;color:#fff;font-size:14px;}
.profile .sub {font-size:11px;color:#c7d3e3;}
.note {padding:10px 14px;border-left:3px solid #d6b15e;background:#172b50;border-radius:6px;color:#dce5f1;font-size:12px;}
.footer-credit {text-align:center;color:#aebed2;font-size:12px;letter-spacing:.4px;padding:18px 0 8px 0;border-top:1px solid #385174;margin-top:22px;}
.footer-credit b {color:#d6b15e;}
div[data-testid="stDataFrame"] {border:1px solid #385174;border-radius:12px;}
</style>''',unsafe_allow_html=True)

st.sidebar.markdown("## 🗳️ Project Controls")
st.sidebar.caption("Big Data Computing | MapReduce demo")
leadership=st.sidebar.radio("Leadership panel",["Current CM","2028 hypothetical scenario"],index=0)
upload=st.sidebar.file_uploader(
    "Upload election-results CSV",
    type=["csv"],
    key="election_results_csv",
    help="For official results only. Required columns: Constituency, Winner, Winner_Party, Winner_Votes, Margin_Votes. Upload Exit Poll responses in the separate Exit Poll section.",
)
workers=st.sidebar.slider("Logical mapper workers",1,8,4)

bundled_data = pd.read_csv(DEFAULT_DATA)
uploaded_election_data = None
upload_read_warning = None
if upload is not None:
    try:
        uploaded_election_data = pd.read_csv(upload)
    except Exception as exc:
        upload_read_warning = f"Could not read the selected election-results CSV: {exc}. The bundled 2024 dataset is being used instead."

data, source_label, upload_warning = select_election_dataset(uploaded_election_data, bundled_data)
if upload_read_warning:
    upload_warning = upload_read_warning
result=run_mapreduce(data,workers=workers)

st.markdown('''<div class="hero"><div class="kicker">BIG DATA COMPUTING • MINI PROJECT</div>
<h1>Elections Data Analytics</h1><p>A MapReduce Approach to Real-Time Data Analysis | Karnataka Lok Sabha 2024</p></div>''',unsafe_allow_html=True)
if upload_warning:
    st.warning(upload_warning)

# Small leadership panel in the sidebar - deliberately informational and non-predictive.
if leadership=="Current CM":
    img=DK_IMG; name="D. K. Shivakumar"; sub="Current Chief Minister of Karnataka • checked 13 Nov 2026"
else:
    img=HDK_IMG; name="H. D. Kumaraswamy"; sub="User-selected 2028 hypothetical scenario • not a prediction"
st.sidebar.markdown(f'''<div class="profile"><img src="{img}" onerror="this.style.display='none'"><div><div class="nm">{html.escape(name)}</div><div class="sub">{html.escape(sub)}</div></div></div>''',unsafe_allow_html=True)
st.sidebar.caption("Leadership details are separate from the 2024 election dataset.")
st.sidebar.markdown("[Current CM source](https://www.dkshivakumar.co.in/) · [HDK image source](https://jds.ind.in/download.php)")

party_filter=st.selectbox("Filter by winning party",["All"]+sorted(data['Winner_Party'].dropna().unique().tolist()))
search=st.text_input("Search constituency or winner",placeholder="Type a constituency or candidate name")
view=data.copy()
if party_filter!="All": view=view[view['Winner_Party']==party_filter]
if search.strip():
    mask=view['Constituency'].str.contains(search,case=False,na=False)|view['Winner'].str.contains(search,case=False,na=False)
    view=view[mask]
view_result=run_mapreduce(view,workers=workers) if len(view)>0 else None

k1,k2,k3,k4=st.columns(4)
party_counts=result.party_summary.set_index('Party')['Seats_Won'].to_dict()
for col,label,value in [(k1,"CONSTITUENCIES",f"{len(data)}"),(k2,"BJP SEATS",str(party_counts.get('BJP',0))),(k3,"INC SEATS",str(party_counts.get('INC',0))),(k4,"JD(S) SEATS",str(party_counts.get('JD(S)',0)))]:
    col.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div></div>',unsafe_allow_html=True)

left,right=st.columns([1,1])
with left:
    st.subheader("Party-wise seat aggregation")
    fig=px.bar(result.party_summary,x="Party",y="Seats_Won",text="Seats_Won",color_discrete_sequence=["#d6b15e"])
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=340,margin=dict(l=8,r=8,t=10,b=10),yaxis_title="Seats won",xaxis_title="Party")
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.subheader("Winning margin distribution")
    fig2=px.pie(result.margin_summary,names="Margin_Band",values="Constituencies",hole=.58,color_discrete_sequence=["#d6b15e","#4b9a91","#709ac8","#8793a7"])
    fig2.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=340,margin=dict(l=8,r=8,t=10,b=10),legend_title="Margin band")
    st.plotly_chart(fig2,use_container_width=True)

st.subheader("Constituency results")
st.caption(f"Showing {len(view)} records • source: {source_label} • changes apply immediately after file upload or filter selection")
display=view[['Constituency','Winner','Winner_Party','Winner_Votes','Margin_Votes','Margin_Band']].sort_values('Margin_Votes',ascending=False)
st.dataframe(display,use_container_width=True,hide_index=True)
st.download_button("Download filtered results CSV",display.to_csv(index=False).encode('utf-8'),file_name="filtered_election_results.csv",mime="text/csv")

st.subheader("MapReduce execution evidence")
m=result.metrics
m1,m2,m3,m4=st.columns(4)
for col,label,value in [(m1,"MAPPER TASKS",m['mapper_tasks']),(m2,"KEY/VALUE EMISSIONS",m['mapper_emissions']),(m3,"SHUFFLE KEYS",m['shuffle_keys']),(m4,"LOCAL PROCESSING (MS)",m['processing_time_ms'])]:
    col.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div></div>',unsafe_allow_html=True)
with st.expander("View reducer output and processing details"):
    st.dataframe(result.party_summary,use_container_width=True,hide_index=True)
    st.dataframe(result.margin_summary,use_container_width=True,hide_index=True)
    st.json(m)


# Added module: an anonymous Exit Poll Analysis demonstration.
st.divider()
st.subheader("Exit Poll Analysis")
st.caption(
    "An additional module for analysing anonymous voter responses. It is separate "
    "from the historical 2024 official-result dataset."
)
st.warning(
    "The bundled sample responses are SIMULATED demonstration data. They were not "
    "collected from voters and are not official exit-poll results or an election forecast."
)

poll_data_path = ROOT / "data" / "exit_poll_responses.csv"
demo_poll_path = ROOT / "data" / "exit_poll_demo.csv"
poll_data_path.parent.mkdir(parents=True, exist_ok=True)
if not poll_data_path.exists():
    pd.DataFrame(columns=["Constituency", "Party_Preference", "Recorded_At"]).to_csv(
        poll_data_path, index=False
    )

st.markdown("**Upload an Exit Poll CSV (separate from the election-results CSV above)**")
st.caption(
    "Each row must represent one anonymous response and include these columns: "
    "Constituency and Party_Preference. Do not upload this file in the election-results uploader."
)
exit_poll_template = pd.DataFrame(columns=["Constituency", "Party_Preference"])
st.download_button(
    "Download Exit Poll CSV template",
    exit_poll_template.to_csv(index=False).encode("utf-8"),
    file_name="exit_poll_template.csv",
    mime="text/csv",
    key="download_exit_poll_template",
)
exit_poll_upload = st.file_uploader(
    "Choose Exit Poll responses CSV",
    type=["csv"],
    key="exit_poll_csv_upload",
    help="Required columns: Constituency and Party_Preference. This upload is analysed only in the Exit Poll section.",
)
poll_upload_error = None
uploaded_poll_data = None
if exit_poll_upload is not None:
    try:
        uploaded_poll_data = pd.read_csv(exit_poll_upload)
    except Exception as exc:
        poll_upload_error = f"Could not read the Exit Poll CSV: {exc}"

with st.expander("Record a new anonymous response", expanded=False):
    st.caption(
        "For classroom demonstration only. No voter name, phone number, address, "
        "or other personal identifier is collected. Responses are saved locally "
        "on this computer."
    )
    with st.form("exit_poll_response_form", clear_on_submit=True):
        response_constituency = st.selectbox(
            "Constituency", sorted(data["Constituency"].astype(str).unique().tolist())
        )
        response_party = st.selectbox(
            "Party the respondent says they voted for", EXIT_POLL_PARTIES
        )
        response_submitted = st.form_submit_button("Save anonymous response")

    if response_submitted:
        from datetime import datetime

        new_response = pd.DataFrame(
            [{
                "Constituency": response_constituency,
                "Party_Preference": response_party,
                "Recorded_At": datetime.now().astimezone().isoformat(timespec="seconds"),
            }]
        )
        existing_responses = pd.read_csv(poll_data_path)
        saved_responses = pd.concat([existing_responses, new_response], ignore_index=True)
        saved_responses.to_csv(poll_data_path, index=False)
        st.session_state["exit_poll_source"] = "My collected responses"
        st.success("Anonymous response saved on this computer.")
        st.rerun()

if uploaded_poll_data is not None:
    poll_data = uploaded_poll_data
    poll_is_demo = False
    poll_source = "Uploaded Exit Poll CSV"
elif poll_upload_error:
    poll_data = pd.DataFrame(columns=["Constituency", "Party_Preference"])
    poll_is_demo = False
    poll_source = "Uploaded Exit Poll CSV"
else:
    if "exit_poll_source" not in st.session_state:
        st.session_state["exit_poll_source"] = "Sample demo responses (simulated)"
    poll_source = st.radio(
        "Choose the responses to analyse",
        ["Sample demo responses (simulated)", "My collected responses"],
        horizontal=True,
        key="exit_poll_source",
    )
    if poll_source == "Sample demo responses (simulated)":
        poll_data = pd.read_csv(demo_poll_path)
        poll_is_demo = True
    else:
        poll_data = pd.read_csv(poll_data_path)
        poll_is_demo = False

poll_errors = validate_exit_poll_data(poll_data)
if poll_upload_error:
    st.error(poll_upload_error)
elif poll_errors:
    st.error("Exit Poll CSV validation failed: " + "; ".join(poll_errors) + ". Use the downloadable template to match the required columns.")
elif poll_data.empty:
    st.info(
        "No responses have been collected yet. Record anonymous responses above, "
        "or switch to the simulated sample dataset to see the analysis."
    )
else:
    poll_summary = summarize_exit_poll(poll_data)
    poll_total = int(len(poll_data))
    poll_constituencies = int(poll_data["Constituency"].nunique())
    poll_leader = poll_summary.iloc[0]

    pc1, pc2, pc3 = st.columns(3)
    pc1.metric("TOTAL RESPONSES", f"{poll_total:,}")
    pc2.metric("CONSTITUENCIES COVERED", str(poll_constituencies))
    pc3.metric(
        "LEADING RESPONSE", f"{poll_leader['Party']} ({poll_leader['Share_Percent']:.1f}%)"
    )

    poll_left, poll_right = st.columns([1.15, 1])
    with poll_left:
        st.markdown("**Party-wise response share**")
        poll_fig = px.bar(
            poll_summary,
            x="Party",
            y="Share_Percent",
            text="Share_Percent",
            color_discrete_sequence=["#d6b15e"],
        )
        poll_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        poll_fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=330,
            margin=dict(l=8, r=8, t=18, b=10),
            yaxis_title="Share of responses (%)",
            xaxis_title="Party preference",
            yaxis=dict(range=[0, max(100, float(poll_summary["Share_Percent"].max()) + 10)]),
        )
        st.plotly_chart(poll_fig, use_container_width=True, key="exit_poll_party_chart")
    with poll_right:
        st.markdown("**Response summary**")
        st.dataframe(poll_summary, use_container_width=True, hide_index=True)
        poll_constituency = st.selectbox(
            "View one constituency",
            sorted(poll_data["Constituency"].astype(str).unique().tolist()),
            key="exit_poll_constituency",
        )
        constituency_poll = poll_data[
            poll_data["Constituency"].astype(str) == poll_constituency
        ]
        constituency_summary = summarize_exit_poll(constituency_poll)
        st.dataframe(constituency_summary, use_container_width=True, hide_index=True)

    st.download_button(
        "Download analysed exit-poll responses CSV",
        poll_data.to_csv(index=False).encode("utf-8"),
        file_name="exit_poll_responses.csv",
        mime="text/csv",
        key="download_exit_poll_csv",
    )
    if poll_is_demo:
        st.caption(
            "Demo source: generated sample responses, not real survey participants. "
            "Use 'My collected responses' after entering your own anonymous classroom responses."
        )
    elif poll_source == "Uploaded Exit Poll CSV":
        st.caption(
            "Source: uploaded anonymous Exit Poll CSV. The percentages describe only "
            "the submitted sample, not the full electorate."
        )
    else:
        st.caption(
            "Source: anonymous responses manually entered in this local application. "
            "The percentages describe only the submitted sample, not the full electorate."
        )

st.markdown('''<div class="note"><b>Data and interpretation note:</b> this project contains 28 historical constituency summary records from the 2024 Karnataka Lok Sabha election. It demonstrates a refreshable, interactive local MapReduce workflow. It is not connected to a live ECI vote-counting API, and the selected 2028 scenario is not an election forecast or endorsement.</div>''',unsafe_allow_html=True)
st.caption("Dataset references: ECI statistical reports (eci.gov.in), data.gov.in 2024 constituency resource, and linked result cross-checks. Current CM reference: dkshivakumar.co.in.")
st.markdown('<div class="footer-credit">Developed by <b>@Hruthik BH</b> · Elections Data Analytics</div>', unsafe_allow_html=True)
