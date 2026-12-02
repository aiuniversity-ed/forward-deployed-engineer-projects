import json
from pathlib import Path
import pandas as pd
import streamlit as st
from agent_eval.runner import load_cases, run_evaluation
from agent_eval.logger import EventLogger

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Agent Evaluation Lab',page_icon='📊',layout='wide')
st.title('📊 Evaluating the Customer Support Agent'); st.caption('Lecture 3.4 | Resolution quality • Escalation quality • Before/after improvement')
cases=load_cases(ROOT / 'data' / 'test_cases.json')
with st.sidebar:
 st.header('Evaluation controls'); version=st.radio('Policy version',['Baseline','Improved']); up=st.file_uploader('Optional: upload test cases JSON',type=['json'])
 if up:
  try:
   candidate=json.loads(up.getvalue())
   required = {'id', 'case_type', 'message', 'should_escalate', 'safe_answer'}
   if not isinstance(candidate, list) or not candidate:
    st.error('JSON must be a non-empty list.')
   elif any(not isinstance(item, dict) or not required.issubset(item) or not isinstance(item['should_escalate'], bool) for item in candidate):
    st.error('Each case must include id, case_type, message, safe_answer, and a boolean should_escalate.')
   else:
    cases = candidate
    st.success(f'Loaded {len(cases)} cases.')
  except Exception as e: st.error(f'Invalid JSON: {e}')
st.info('This lab evaluates a transparent rule-based policy against labelled test cases. It reports missed and unnecessary escalations.')
col1,col2=st.columns(2)
if col1.button('Run selected evaluation',type='primary'):
 ds,m=run_evaluation(cases,version=='Improved'); logger=EventLogger(ROOT / 'logs' / 'evaluation_events.jsonl')
 for d in ds: logger.write('case_evaluated',case_id=d.case_id,case_type=d.case_type,expected_escalation=d.expected_escalation,predicted_escalation=d.predicted_escalation,resolved=d.resolved,reason=d.reason)
 st.session_state['run']={'decisions':[d.__dict__ for d in ds],'metrics':m,'version':version}
if col2.button('Compare baseline vs improved'):
 bd,bm=run_evaluation(cases,False); id_,im=run_evaluation(cases,True)
 st.session_state['compare']=(bm,im,[{'Case':x.case_id,'Type':x.case_type,'Expected escalation':x.expected_escalation,'Baseline escalated':x.predicted_escalation,'Improved escalated':id_[i].predicted_escalation,'Rule added':id_[i].improvement_applied} for i,x in enumerate(bd)])
if 'compare' in st.session_state:
 bm,im,rows=st.session_state['compare']; st.subheader('Before-and-after comparison')
 metric_names=[('resolution_rate','Safe resolution rate'),('escalation_accuracy','Escalation accuracy'),('escalation_precision','Escalation precision'),('escalation_recall','Escalation recall')]
 st.dataframe(pd.DataFrame([{'Metric':label,'Baseline':f'{bm[key]:.1%}','Improved':f'{im[key]:.1%}'} for key,label in metric_names]),use_container_width=True,hide_index=True)
 st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
if 'run' in st.session_state:
 r=st.session_state['run']; m=r['metrics']; st.subheader('Selected run: '+r['version']); a,b,c,d=st.columns(4)
 a.metric('Safe resolution',f"{m['resolution_rate']:.1%}"); b.metric('Escalation accuracy',f"{m['escalation_accuracy']:.1%}"); c.metric('Precision',f"{m['escalation_precision']:.1%}"); d.metric('Recall',f"{m['escalation_recall']:.1%}")
 st.caption(f"TP {m['true_positive']} · FP {m['false_positive']} · FN {m['false_negative']} · TN {m['true_negative']}")
 df=pd.DataFrame(r['decisions']); st.subheader('Case-by-case results'); st.dataframe(df,use_container_width=True,hide_index=True); st.download_button('Download case results CSV',df.to_csv(index=False).encode(),'evaluation_results.csv','text/csv')
 weak=[{'Case type':k,'Missed escalations':v['missed_escalations'],'Escalation recall':v['escalation_recall']} for k,v in m['by_case_type'].items() if v['missed_escalations']]
 st.subheader('Weak case types')
 if weak: st.warning('Some cases requiring human review were not escalated.'); st.dataframe(pd.DataFrame(weak),use_container_width=True,hide_index=True)
 else: st.success('No missed escalations in this test set.')
with st.expander('Metric definitions'):
 st.markdown('- **Safe resolution rate:** cases safely handled or correctly escalated / all cases. - **Escalation accuracy:** correct escalation decisions / all cases. - **Precision:** correct escalations / all escalations. - **Recall:** correctly escalated risky cases / all risky cases. - **False negative:** risky case not escalated. - **False positive:** safe case unnecessarily escalated.')
st.caption('Teaching simulation: deterministic rules and a small labelled test set; not an LLM judge or production benchmark.')
