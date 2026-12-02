import json
import streamlit as st
from core.parser import load_spec
from core.comparator import compare_specs
from core.risk_analyzer import calculate_risk, summarize_changes
from core.report_generator import build_markdown_report

st.set_page_config(page_title='PatchPilot | API Compatibility', page_icon='🛠️', layout='wide')
st.markdown('''<style>
.stApp{background:#0b1020}[data-testid="stSidebar"]{background:#111a2e}
.hero{padding:1.4rem;border:1px solid #273653;border-radius:18px;background:linear-gradient(115deg,#172744,#111a2e);margin-bottom:1rem}
.kicker{color:#8fb7ff;text-transform:uppercase;letter-spacing:.13em;font-size:.72rem;font-weight:700}
.hero h1{color:#f4f7ff;margin:.3rem 0}.hero p{color:#b8c5dc;margin:0}
.metric{background:#121d32;border:1px solid #263957;border-radius:14px;padding:1rem;min-height:105px}
.metric-label{color:#9eacc4;font-size:.83rem}.metric-value{color:#f4f7ff;font-size:1.8rem;font-weight:750}.metric-help{color:#8294b2;font-size:.75rem}
</style>''', unsafe_allow_html=True)
with st.sidebar:
    st.markdown('## 🛠️ PatchPilot'); st.caption('API compatibility workspace'); st.divider()
    st.markdown('**Workflow**\n\n1. Upload two API specs\n2. Compare changes\n3. Review risk\n4. Export report')
    st.divider(); st.caption('Accepts OpenAPI YAML / YML / JSON')
    st.info('Findings are heuristic. Review them before making release decisions.')
st.markdown('<div class="hero"><div class="kicker">Developer quality tool</div><h1>API Change Intelligence</h1><p>Catch potentially breaking API changes before they reach your users.</p></div>', unsafe_allow_html=True)
a,b=st.columns(2,gap='large')
with a: st.markdown('### 01 · Baseline'); old_file=st.file_uploader('Older API specification',type=['yaml','yml','json'],key='old')
with b: st.markdown('### 02 · Candidate'); new_file=st.file_uploader('Newer API specification',type=['yaml','yml','json'],key='new')
if st.button('🔍 Compare API versions',type='primary',use_container_width=True,disabled=not(old_file and new_file)):
    try:
        old=load_spec(old_file.getvalue()); new=load_spec(new_file.getvalue()); changes=compare_specs(old,new); score,level=calculate_risk(changes)
        st.session_state['result']={'changes':changes,'score':score,'level':level,'old_title':old.get('info',{}).get('title','Older API'),'old_version':old.get('info',{}).get('version','Unknown'),'new_title':new.get('info',{}).get('title','Newer API'),'new_version':new.get('info',{}).get('version','Unknown')}
    except Exception as e: st.error(f'Unable to compare these specifications: {e}')
r=st.session_state.get('result')
if r:
    changes=r['changes']; s=summarize_changes(changes); st.divider(); st.markdown('### Comparison overview')
    cols=st.columns(4); vals=[('Total changes',len(changes),'All detected differences'),('Breaking changes',s['breaking'],'Needs compatibility review'),('Risk score',f"{r['score']}/100",'Rule-based estimate'),('Risk level',r['level'],'Based on breaking findings')]
    for col,(label,value,helptext) in zip(cols,vals): col.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-help">{helptext}</div></div>',unsafe_allow_html=True)
    x,y=st.columns(2); x.markdown(f"**Baseline:** {r['old_title']} · {r['old_version']}"); y.markdown(f"**Candidate:** {r['new_title']} · {r['new_version']}")
    if not changes: st.success('No differences detected in supported comparison areas.')
    else:
        c1,c2=st.columns(2)
        with c1:
            st.markdown('#### Change severity')
            severity_items=[('Breaking',s['breaking']),('Review',s['review']),('Informational',s['informational'])]
            total=max(sum(v for _,v in severity_items),1)
            for label,count in severity_items:
                st.write(f'**{label}** · {count}')
                st.progress(count/total)
        with c2:
            st.markdown('#### Changes by category')
            max_count=max(s['by_category'].values(),default=1)
            for category,count in sorted(s['by_category'].items(),key=lambda item:item[1],reverse=True):
                st.write(f'**{category}** · {count}')
                st.progress(count/max_count)
        st.markdown('### Detailed change report'); choice=st.selectbox('Filter findings',['All changes','Breaking only','Review only','Informational only'])
        shown=[c for c in changes if choice=='All changes' or c['severity']==choice.replace(' only','')]
        for c in shown:
            icon={'Breaking':'🔴','Review':'🟡','Informational':'🟢'}[c['severity']]
            with st.expander(f"{icon} {c['severity']} · {c['summary']}"):
                st.write(c['details']); st.caption(f"Category: {c['category']} | Location: {c.get('location','—')}")
    report={'tool':'PatchPilot','baseline':{'title':r['old_title'],'version':r['old_version']},'candidate':{'title':r['new_title'],'version':r['new_version']},'risk_score':r['score'],'risk_level':r['level'],'summary':s,'changes':changes}
    e1,e2=st.columns(2)
    with e1: st.download_button('⬇ Download JSON report',json.dumps(report,indent=2),file_name='patchpilot-report.json',mime='application/json',use_container_width=True)
    with e2: st.download_button('⬇ Download Markdown report',build_markdown_report(report),file_name='patchpilot-report.md',mime='text/markdown',use_container_width=True)
else:
    st.divider(); st.markdown('### How it works'); c1,c2,c3=st.columns(3); c1.markdown('**01 · Parse**\n\nRead OpenAPI YAML or JSON.'); c2.markdown('**02 · Compare**\n\nInspect endpoints, parameters, request bodies and schemas.'); c3.markdown('**03 · Explain**\n\nPrioritize changes and export reports.')
st.divider(); st.caption('PatchPilot · B.Tech portfolio project · Heuristic findings require manual review.')
