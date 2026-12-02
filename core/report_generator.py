def build_markdown_report(report):
    b,c,s=report['baseline'],report['candidate'],report['summary']
    lines=['# PatchPilot API Compatibility Report','',f"- **Baseline:** {b['title']} ({b['version']})",f"- **Candidate:** {c['title']} ({c['version']})",f"- **Risk score:** {report['risk_score']}/100",f"- **Risk level:** {report['risk_level']}",'','## Summary',f"- Breaking: {s['breaking']}",f"- Review: {s['review']}",f"- Informational: {s['informational']}",'','## Findings']
    if not report['changes']: lines.append('No differences detected in supported comparison areas.')
    for x in report['changes']: lines += [f"### [{x['severity']}] {x['summary']}",f"- Category: {x['category']}",f"- Location: {x.get('location','—')}",'',x['details'],'']
    lines += ['## Important note','Findings and risk score are heuristic. Validate against your API contract and compatibility policy.']
    return '\n'.join(lines)
