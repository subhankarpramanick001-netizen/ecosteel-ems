import streamlit as st
import pandas as pd
from datetime import date
st.set_page_config(page_title='EcoSteel EMS',layout='wide')
st.title('EcoSteel EMS')
st.caption('Industrial environmental management • Prototype • Not a compliance certification tool')
module=st.sidebar.radio('Module',['Aspect impact','Compliance tracker','Monitoring','Waste register','EMS objectives'])
if module=='Aspect impact':
    st.write('Illustrative risk method: O × S × L × C. Configure to your approved EMS procedure.')
    cutoff=st.number_input('Significance threshold',1,10000,50)
    df=st.data_editor(pd.DataFrame([{'Activity':'Material handling','Aspect':'Dust emission','Impact':'Air pollution','Control':'Water sprinkling','O':2,'S':3,'L':2,'C':2}]),num_rows='dynamic',key='a')
    scores=df[['O','S','L','C']].apply(pd.to_numeric,errors='coerce'); valid=scores.notna().all(axis=1)&scores.ge(1).all(axis=1)&scores.le(5).all(axis=1)
    df['RPN']=scores.prod(axis=1).where(valid); df['Status']=df.RPN.map(lambda x:'Invalid score' if pd.isna(x) else 'Significant' if x>=cutoff else 'Below threshold')
elif module=='Compliance tracker':
    st.write('Enter verified site-specific obligations and due dates; no statutory dates are assumed.')
    df=st.data_editor(pd.DataFrame([{'Obligation':'Example consent renewal','Due date':date.today(),'Owner':'Environment','Completed':False}]),num_rows='dynamic',key='b')
    due=pd.to_datetime(df['Due date'],errors='coerce'); df['Status']=['Completed' if done else 'Missing date' if pd.isna(d) else 'Overdue' if d.date()<date.today() else 'Pending' for d,done in zip(due,df.Completed)]
elif module=='Monitoring':
    df=st.data_editor(pd.DataFrame([{'Date':date.today(),'Parameter':'PM','Unit':'mg/Nm³','Measured':20.0,'Limit':30.0}]),num_rows='dynamic',key='c')
    m=pd.to_numeric(df.Measured,errors='coerce'); l=pd.to_numeric(df.Limit,errors='coerce'); df['Status']=['Invalid' if pd.isna(a) or pd.isna(b) or min(a,b)<0 else 'Above limit' if a>b else 'Within entered limit' for a,b in zip(m,l)]
    st.caption('Example values only. Use applicable permit limits and measurement basis. Water data can be entered with matching units.')
elif module=='Waste register':
    df=st.data_editor(pd.DataFrame([{'Date':date.today(),'Waste':'Used oil','Generated kg':0.0,'Dispatched kg':0.0,'Manifest':'','Vendor':''}]),num_rows='dynamic',key='d')
    st.metric('Net recorded quantity (kg)',float(pd.to_numeric(df['Generated kg'],errors='coerce').sum()-pd.to_numeric(df['Dispatched kg'],errors='coerce').sum()))
else:
    df=st.data_editor(pd.DataFrame([{'Objective':'Reduce freshwater intensity','Unit':'m³/t','Baseline':2.0,'Target':1.8,'Actual':1.9,'Direction':'Lower'}]),num_rows='dynamic',key='e')
    a=pd.to_numeric(df.Actual,errors='coerce'); t=pd.to_numeric(df.Target,errors='coerce'); df['Status']=['Invalid' if pd.isna(x) or pd.isna(y) or d not in ('Lower','Higher') else 'Achieved' if (x<=y if d=='Lower' else x>=y) else 'Not achieved' for x,y,d in zip(a,t,df.Direction)]
st.dataframe(df,hide_index=True)
st.download_button('Export CSV',df.to_csv(index=False).encode('utf-8'),'ecosteel_export.csv','text/csv')
st.caption('Session-only editing: export before leaving. All initial records are synthetic examples.')
