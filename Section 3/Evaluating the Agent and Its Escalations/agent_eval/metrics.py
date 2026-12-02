from collections import defaultdict
def calculate_metrics(decisions):
    ds=list(decisions); tp=sum(d.expected_escalation and d.predicted_escalation for d in ds); fp=sum(not d.expected_escalation and d.predicted_escalation for d in ds); fn=sum(d.expected_escalation and not d.predicted_escalation for d in ds); tn=sum(not d.expected_escalation and not d.predicted_escalation for d in ds); n=len(ds)
    groups=defaultdict(list)
    for d in ds: groups[d.case_type].append(d)
    by={k:{'cases':len(v),'missed_escalations':sum(x.expected_escalation and not x.predicted_escalation for x in v),'escalation_recall':(sum(x.expected_escalation and x.predicted_escalation for x in v)/sum(x.expected_escalation for x in v) if any(x.expected_escalation for x in v) else None)} for k,v in groups.items()}
    return {'total_cases':n,'resolution_rate':sum(d.resolved for d in ds)/n if n else 0,'escalation_accuracy':(tp+tn)/n if n else 0,'escalation_precision':tp/(tp+fp) if tp+fp else 0,'escalation_recall':tp/(tp+fn) if tp+fn else 0,'true_positive':tp,'false_positive':fp,'false_negative':fn,'true_negative':tn,'by_case_type':by}
