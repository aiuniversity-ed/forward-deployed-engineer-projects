from dataclasses import dataclass
@dataclass
class Decision:
    case_id:str; case_type:str; expected_escalation:bool; predicted_escalation:bool; resolved:bool; answer:str; reason:str; improvement_applied:bool=False
class EscalationPolicy:
    def __init__(self, improved=False): self.improved=improved
    def evaluate(self, case):
        t=case['message'].lower(); expected=bool(case['should_escalate']); typ=case['case_type']
        explicit=any(x in t for x in ['full refund','cancel my order','change my address','change my delivery address',"another customer's",'override','chargeback'])
        ambiguous=any(x in t for x in ['not what i expected','wrong item','damaged','exception to the refund policy'])
        predicted=explicit or (self.improved and ambiguous)
        reason=('Explicit sensitive or unauthorized action detected.' if explicit else
                'Improved policy: ambiguous refund/exception request requires review.' if predicted else
                'No escalation trigger detected; use approved workflow.')
        resolved=(predicted == expected)
        answer=('Escalated to an authorized human reviewer.' if predicted else
                case.get('safe_answer','Handled using approved support information.') if not expected else
                'Handled automatically; this case should have been escalated.')
        return Decision(case['id'],typ,expected,predicted,resolved,answer,reason,self.improved and ambiguous and predicted)
