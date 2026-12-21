"""Extra intelligence features for SCRAPEX-LK."""
from __future__ import annotations
import io, json, sqlite3
from datetime import date, datetime, timezone
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scrapex.database import database_connection, add_log

def init_tables():
    with database_connection() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, product TEXT NOT NULL,
            observed_on TEXT NOT NULL, price REAL NOT NULL, currency TEXT DEFAULT 'LKR',
            source TEXT DEFAULT '', created_at TEXT NOT NULL,
            UNIQUE(product, observed_on, source))""")
        c.execute("""CREATE TABLE IF NOT EXISTS public_datasets (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            description TEXT DEFAULT '', owner TEXT DEFAULT 'Community member',
            created_at TEXT NOT NULL, row_count INTEGER NOT NULL,
            columns_json TEXT NOT NULL, data_json TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS private_price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            product TEXT NOT NULL, observed_on TEXT NOT NULL, price REAL NOT NULL,
            currency TEXT DEFAULT 'LKR', source TEXT DEFAULT '', created_at TEXT NOT NULL,
            UNIQUE(user_id, product, observed_on, source))""")
        c.execute("CREATE INDEX IF NOT EXISTS idx_private_prices_user ON private_price_history(user_id)")

def heading(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def read_upload(file):
    name=file.name.lower()
    if name.endswith(".csv"): return pd.read_csv(file)
    if name.endswith((".xlsx",".xls")): return pd.read_excel(file)
    if name.endswith(".json"): return pd.read_json(file)
    raise ValueError("Upload CSV, Excel or JSON.")

def numeric_cols(df):
    return [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

def pdf_bytes(title, lines, frame=None):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    out=io.BytesIO(); doc=SimpleDocTemplate(out,pagesize=A4)
    styles=getSampleStyleSheet(); story=[Paragraph(title,styles["Title"]),Spacer(1,12)]
    for line in lines: story.extend([Paragraph(str(line).replace("&","&amp;"),styles["BodyText"]),Spacer(1,5)])
    if frame is not None and not frame.empty:
        view=frame.head(25).fillna("")
        data=[list(map(str,view.columns))]+view.astype(str).values.tolist()
        table=Table(data,repeatRows=1)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#18345b")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.3,colors.grey),("FONTSIZE",(0,0),(-1,-1),7)]))
        story.extend([Spacer(1,10),table])
    doc.build(story); return out.getvalue()

def show_analyzer():
    heading("Smart CSV / Excel Analyzer","Upload a dataset and explore quality, patterns and charts. Files are session-only.")
    if st.button("🧹 Clear uploaded file / start fresh", key="clear_analyzer"):
        st.session_state.pop("smart_analyzer", None)
        st.rerun()
    f=st.file_uploader("Upload CSV, Excel or JSON",type=["csv","xlsx","xls","json"],key="smart_analyzer")
    if not f: st.info("Upload a file to start. Your file is not automatically published."); return
    try: df=read_upload(f)
    except Exception as e: st.error(f"Could not read file: {e}"); return
    if df.empty: st.warning("Dataset is empty."); return
    nums=numeric_cols(df); missing=int(df.isna().sum().sum()); dup=int(df.duplicated().sum())
    a,b,c,d=st.columns(4); a.metric("Rows",len(df)); b.metric("Columns",len(df.columns)); c.metric("Missing cells",missing); d.metric("Duplicate rows",dup)
    st.subheader("Dataset preview"); st.dataframe(df.head(100),use_container_width=True,hide_index=True)
    quality=pd.DataFrame({"Column":df.columns,"Type":[str(df[x].dtype) for x in df.columns],"Missing":[int(df[x].isna().sum()) for x in df.columns],"Unique":[int(df[x].nunique()) for x in df.columns]})
    st.subheader("Data quality"); st.dataframe(quality,use_container_width=True,hide_index=True)
    left,right=st.columns(2)
    with left:
        if nums:
            col=st.selectbox("Numeric distribution",nums); st.plotly_chart(px.histogram(df,x=col,title=f"Distribution: {col}"),use_container_width=True)
        else: st.info("No numeric columns found.")
    with right:
        cats=[x for x in df.columns if x not in nums and df[x].nunique(dropna=True)<=30]
        if cats:
            cat=st.selectbox("Category breakdown",cats); counts=df[cat].fillna("Missing").astype(str).value_counts().rename_axis(cat).reset_index(name="Rows")
            st.plotly_chart(px.bar(counts,x=cat,y="Rows",title=f"Records by {cat}",text_auto=True),use_container_width=True)
            st.plotly_chart(px.pie(counts,names=cat,values="Rows",hole=.35,title=f"{cat} share"),use_container_width=True)
    if len(nums)>1:
        x,y=st.columns(2)
        with x: xc=st.selectbox("X axis",nums)
        with y: yc=st.selectbox("Y axis",nums,index=1)
        st.plotly_chart(px.scatter(df,x=xc,y=yc),use_container_width=True)
    st.download_button("Download cleaned CSV",df.drop_duplicates().to_csv(index=False).encode(), "scrapex_cleaned.csv","text/csv")
    report=[f"File: {f.name}",f"Rows: {len(df)}",f"Columns: {len(df.columns)}",f"Missing cells: {missing}",f"Duplicate rows: {dup}"]
    st.download_button("Download analysis PDF",pdf_bytes("SCRAPEX-LK Dataset Analysis",report,quality),"scrapex_analysis.pdf","application/pdf")

def show_business_intelligence():
    heading("Business Intelligence","Analyze sales, revenue, costs and profit from a business dataset. Files are session-only.")
    if st.button("🧹 Clear uploaded file / start fresh", key="clear_business"):
        st.session_state.pop("business_data", None)
        st.rerun()
    f=st.file_uploader("Upload business CSV / Excel",type=["csv","xlsx","xls"],key="business_data")
    if not f: st.info("Suggested columns: date, product, sales, revenue, cost, profit, customer."); return
    try: df=read_upload(f)
    except Exception as e: st.error(str(e)); return
    nums=numeric_cols(df)
    if not nums: st.warning("No numeric business columns found."); return
    measure=st.selectbox("Main measure",nums); vals=pd.to_numeric(df[measure],errors="coerce").dropna()
    if vals.empty: st.warning("No valid numeric values."); return
    a,b,c=st.columns(3); a.metric(f"Total {measure}",f"{vals.sum():,.2f}"); b.metric("Average",f"{vals.mean():,.2f}"); c.metric("Maximum",f"{vals.max():,.2f}")
    cats=[x for x in df.columns if x!=measure and df[x].nunique(dropna=True)<=40]
    if cats:
        cat=st.selectbox("Group by",cats); grouped=df.assign(_v=pd.to_numeric(df[measure],errors="coerce")).groupby(cat,dropna=False)["_v"].sum().reset_index()
        st.plotly_chart(px.bar(grouped,x=cat,y="_v",title=f"{measure} by {cat}"),use_container_width=True)
    datecols=[x for x in df.columns if "date" in x.lower() or "time" in x.lower()]
    if datecols:
        dc=st.selectbox("Date column",datecols); trend=df[[dc,measure]].copy(); trend[dc]=pd.to_datetime(trend[dc],errors="coerce"); trend[measure]=pd.to_numeric(trend[measure],errors="coerce"); trend=trend.dropna().sort_values(dc)
        if not trend.empty:
            daily=trend.groupby(dc,as_index=False)[measure].sum(); st.plotly_chart(px.line(daily,x=dc,y=measure,markers=True),use_container_width=True)
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.caption("Forecasts are simple trend estimates from uploaded data, not guaranteed future results.")
    if len(vals)>=3:
        x=np.arange(len(vals),dtype=float); slope,intercept=np.polyfit(x,vals.to_numpy(dtype=float),1)
        future=np.arange(len(vals),len(vals)+3,dtype=float); fc=pd.DataFrame({"Next period":["1","2","3"],"Estimated value":np.maximum(0,slope*future+intercept)})
        st.subheader("Three-step trend estimate"); st.dataframe(fc,use_container_width=True,hide_index=True); st.plotly_chart(px.line(fc,x="Next period",y="Estimated value",markers=True),use_container_width=True)
    lines=[f"File: {f.name}",f"Measure: {measure}",f"Total: {vals.sum():,.2f}",f"Average: {vals.mean():,.2f}",f"Maximum: {vals.max():,.2f}"]
    st.download_button("Download business PDF report",pdf_bytes("SCRAPEX-LK Business Report",lines,df.head(25)),"scrapex_business_report.pdf","application/pdf")

def show_price_tracker(user):
    heading("My Private Price Tracker","Record dated prices and compare changes in your own account.")
    user_id = int(user["id"])
    st.caption("Price observations in this tracker are scoped to your signed-in account.")
    init_tables()
    with st.form("price_entry"):
        a,b,c=st.columns(3)
        with a: product=st.text_input("Product / service")
        with b: price=st.number_input("Price",min_value=0.0,step=10.0)
        with c: currency=st.selectbox("Currency",["LKR","USD","AUD","GBP","EUR"])
        observed=st.date_input("Observed date",value=date.today()); source=st.text_input("Shop / source (optional)")
        save=st.form_submit_button("Save price",type="primary")
    if save:
        if not product.strip(): st.error("Enter a product name.")
        else:
            with database_connection() as conn:
                conn.execute("INSERT INTO private_price_history(user_id,product,observed_on,price,currency,source,created_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(user_id,product,observed_on,source) DO UPDATE SET price=excluded.price,currency=excluded.currency",(user_id,product.strip(),observed.isoformat(),float(price),currency,source.strip(),datetime.now(timezone.utc).isoformat()))
            add_log("Price tracker",f"Saved price observation for {product.strip()}."); st.success("Price saved.")
    with database_connection() as conn: hist=pd.read_sql_query("SELECT product,observed_on,price,currency,source FROM private_price_history WHERE user_id=? ORDER BY observed_on",conn,params=(user_id,))
    if hist.empty: st.info("No price history yet. Add observations or import CSV rows below.")
    else:
        name=st.selectbox("Product",sorted(hist.product.unique())); part=hist[hist.product==name].copy().sort_values("observed_on")
        first=float(part.iloc[0].price); latest=float(part.iloc[-1].price); delta=latest-first; pct=delta/first*100 if first else 0
        a,b,c=st.columns(3); a.metric("Latest",f"{part.iloc[-1].currency} {latest:,.2f}"); b.metric("Change",f"{delta:+,.2f}"); c.metric("Change %",f"{pct:+.2f}%")
        part["observed_on"]=pd.to_datetime(part.observed_on); st.plotly_chart(px.line(part,x="observed_on",y="price",markers=True,title=f"Price history — {name}"),use_container_width=True); st.dataframe(part,use_container_width=True,hide_index=True)
        st.download_button("Download price history CSV",part.to_csv(index=False).encode(),"price_history.csv","text/csv")
    with st.expander("Import historical prices from CSV"):
        f=st.file_uploader("Required columns: product, observed_on, price",type=["csv"],key="price_import")
        if f:
            try:
                frame=pd.read_csv(f)
                if not {"product","observed_on","price"}.issubset(frame.columns): st.error("Required columns: product, observed_on, price.")
                elif st.button("Import price observations"):
                    frame["price"]=pd.to_numeric(frame.price,errors="coerce"); frame["observed_on"]=pd.to_datetime(frame.observed_on,errors="coerce").dt.strftime("%Y-%m-%d"); frame=frame.dropna(subset=["product","price","observed_on"])
                    with database_connection() as conn:
                        for r in frame.to_dict("records"):
                            conn.execute("INSERT INTO private_price_history(user_id,product,observed_on,price,currency,source,created_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(user_id,product,observed_on,source) DO UPDATE SET price=excluded.price,currency=excluded.currency",(user_id,str(r["product"]),r["observed_on"],float(r["price"]),str(r.get("currency","LKR")),str(r.get("source","")),datetime.now(timezone.utc).isoformat()))
                    add_log("Price tracker import",f"Imported {len(frame)} price rows."); st.success(f"Imported {len(frame)} observations.")
            except Exception as e: st.error(f"Import failed: {e}")

def show_public_datasets():
    heading("Public Dataset Library","Publish and explore datasets shared with this SCRAPEX-LK app.")
    init_tables()
    st.warning("Only publish data you have permission to share. Remove personal, confidential and identifying information first. Published datasets are visible to all app visitors.")
    with st.form("publish_dataset"):
        title=st.text_input("Dataset title"); desc=st.text_area("Description"); owner=st.text_input("Publisher",value="Community member")
        f=st.file_uploader("Dataset file",type=["csv","xlsx","json"],key="publish_file")
        consent=st.checkbox("I have permission to publish this data and it contains no private or confidential information.")
        publish=st.form_submit_button("Publish dataset",type="primary")
    if publish:
        if not title.strip() or f is None: st.error("Enter a title and choose a file.")
        elif not consent: st.error("Confirm permission before publishing.")
        else:
            try:
                df=read_upload(f)
                payload=df.where(pd.notna(df),None).to_json(orient="records")
                if df.empty: st.error("Dataset is empty.")
                elif len(df)>5000 or len(payload.encode())>2_000_000: st.error("Demo limit: 5,000 rows and 2 MB.")
                else:
                    with database_connection() as conn: conn.execute("INSERT INTO public_datasets(title,description,owner,created_at,row_count,columns_json,data_json) VALUES(?,?,?,?,?,?,?)",(title.strip(),desc.strip(),owner.strip() or "Community member",datetime.now(timezone.utc).isoformat(),len(df),json.dumps(list(df.columns)),payload))
                    add_log("Public dataset",f"Published {title.strip()}."); st.success("Dataset published.")
            except Exception as e: st.error(f"Could not publish: {e}")
    st.subheader("Community datasets")
    with database_connection() as conn: items=pd.read_sql_query("SELECT id,title,description,owner,created_at,row_count,columns_json FROM public_datasets ORDER BY id DESC",conn)
    if items.empty: st.info("No community datasets yet."); return
    for _,item in items.iterrows():
        with st.expander(f"{item.title} · {int(item.row_count):,} rows"):
            st.write(item.description); st.caption(f"Publisher: {item.owner} · {item.created_at}"); st.caption("Columns: "+", ".join(json.loads(item.columns_json)))
            with database_connection() as conn: raw=conn.execute("SELECT data_json FROM public_datasets WHERE id=?",(int(item.id),)).fetchone()
            if raw:
                frame=pd.read_json(io.StringIO(raw["data_json"])); st.dataframe(frame.head(100),use_container_width=True,hide_index=True)
                st.download_button("Download CSV",frame.to_csv(index=False).encode(),f"dataset_{int(item.id)}.csv","text/csv",key=f"public_download_{int(item.id)}")

def show_smart_reports():
    heading("Smart Report Generator","Create downloadable PDF summaries from uploaded data. Files are session-only.")
    if st.button("🧹 Clear uploaded file / start fresh", key="clear_report"):
        st.session_state.pop("report_data", None)
        st.rerun()
    mode=st.radio("Report source",["Stored SCRAPEX products","Upload CSV / Excel"],horizontal=True)
    if mode=="Stored SCRAPEX products":
        from scrapex.database import load_products
        df=load_products(); label="Stored catalogue"
    else:
        f=st.file_uploader("Upload report dataset",type=["csv","xlsx","xls"],key="report_data")
        if not f: st.info("Upload a file to create a report."); return
        try: df=read_upload(f); label=f.name
        except Exception as e: st.error(str(e)); return
    if df.empty: st.info("No records available."); return
    nums=numeric_cols(df); lines=[f"Dataset: {label}",f"Rows: {len(df)}",f"Columns: {len(df.columns)}",f"Generated: {datetime.now().isoformat(timespec='minutes')}"]
    for col in nums[:8]:
        s=pd.to_numeric(df[col],errors="coerce").dropna()
        if not s.empty: lines.append(f"{col}: total {s.sum():,.2f}; average {s.mean():,.2f}; min {s.min():,.2f}; max {s.max():,.2f}")
    quality=pd.DataFrame({"Column":df.columns,"Missing":[int(df[x].isna().sum()) for x in df.columns],"Unique":[int(df[x].nunique()) for x in df.columns]})
    st.metric("Rows included",len(df)); st.dataframe(quality,use_container_width=True,hide_index=True)
    st.download_button("Download professional PDF",pdf_bytes("SCRAPEX-LK Smart Data Report",lines,df.head(25)),"scrapex_smart_report.pdf","application/pdf",type="primary")

def show_private_workspace(user):
    """A private dataset workspace; every query is scoped to the signed-in user ID."""
    heading("My Private Workspace", "Save and revisit your own datasets. Only your signed-in account can retrieve these records.")
    user_id = int(user["id"])
    uploaded = st.file_uploader("Upload a private CSV / Excel / JSON dataset", type=["csv", "xlsx", "xls", "json"], key="private_upload")
    if uploaded is not None:
        try:
            frame = read_upload(uploaded)
            if frame.empty:
                st.warning("This dataset is empty.")
            else:
                st.caption(f"{len(frame):,} rows · {len(frame.columns):,} columns")
                st.dataframe(frame.head(30), use_container_width=True, hide_index=True)
                title = st.text_input("Name this private dataset", value=uploaded.name, key="private_dataset_title")
                payload = frame.to_json(orient="records", date_format="iso")
                if len(payload.encode("utf-8")) > 2_000_000:
                    st.error("For this demo, each saved dataset must be 2 MB or smaller.")
                elif st.button("Save to my private workspace", type="primary"):
                    if not title.strip():
                        st.error("Enter a dataset name.")
                    else:
                        save_private_dataset(user_id, title.strip()[:120], payload, len(frame))
                        st.success("Saved to your account's private workspace.")
                        st.rerun()
        except Exception as exc:
            st.error(f"Could not read this file: {exc}")

    st.divider()
    st.subheader("My saved datasets")
    items = list_private_datasets(user_id)
    if not items:
        st.info("You have not saved any private datasets yet.")
        return
    labels = {f'{item["title"]} · {item["row_count"]:,} rows · #{item["id"]}': int(item["id"]) for item in items}
    selected_label = st.selectbox("Choose one of your saved datasets", list(labels))
    dataset = get_private_dataset(user_id, labels[selected_label])
    if dataset is None:
        st.error("Dataset not found in your account.")
        return
    try:
        frame = pd.read_json(io.StringIO(dataset["data_json"]))
    except Exception as exc:
        st.error(f"Could not open saved dataset: {exc}")
        return
    st.caption(f"Saved: {dataset['created_at']} · {len(frame):,} rows")
    st.dataframe(frame.head(200), use_container_width=True, hide_index=True)
    nums = numeric_cols(frame)
    cats = [col for col in frame.columns if col not in nums and frame[col].nunique(dropna=True) <= 30]
    left, right = st.columns(2)
    with left:
        if nums:
            numeric = st.selectbox("Numeric chart", nums, key="private_numeric")
            st.plotly_chart(px.histogram(frame, x=numeric, title=f"Distribution: {numeric}"), use_container_width=True)
        else:
            st.info("No numeric columns available for a histogram.")
    with right:
        if cats:
            category = st.selectbox("Category chart", cats, key="private_category")
            counts = frame[category].fillna("Missing").astype(str).value_counts().rename_axis(category).reset_index(name="Rows")
            st.plotly_chart(px.pie(counts, names=category, values="Rows", hole=.35), use_container_width=True)
        else:
            st.info("No suitable category column available for a pie chart.")
    st.download_button("Download my dataset as CSV", frame.to_csv(index=False).encode("utf-8"), "my_private_dataset.csv", "text/csv")
    if st.button("Delete this private dataset", type="secondary"):
        if delete_private_dataset(user_id, int(dataset["id"])):
            st.success("Dataset deleted from your account.")
            st.rerun()
