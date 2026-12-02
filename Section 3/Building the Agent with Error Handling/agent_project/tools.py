class ToolError(Exception):
    """Expected transient tool failure."""
class FailurePlan:
    def __init__(self, failures_before_success=0):
        self.failures_before_success = failures_before_success
        self.failures_seen = 0
    def should_fail(self):
        if self.failures_seen < self.failures_before_success:
            self.failures_seen += 1
            return True
        return False
class SupportTools:
    def __init__(self, failure_plan=None):
        self.failure_plan = failure_plan or FailurePlan()
        self.orders = {
            "ORD-1042": {"status": "Shipped", "estimated_delivery": "Tomorrow"},
            "ORD-2048": {"status": "Processing", "estimated_delivery": "In 2 days"},
        }
    def _maybe_fail(self, name):
        if self.failure_plan.should_fail():
            raise ToolError(f"Temporary simulated failure in {name}")
    def get_order_status(self, order_id, customer_verified):
        self._maybe_fail("get_order_status")
        if not customer_verified: raise PermissionError("Identity verification is required.")
        if order_id not in self.orders: raise ToolError(f"Order {order_id} was not found.")
        return {"order_id": order_id, **self.orders[order_id]}
    def search_faq(self, query):
        self._maybe_fail("search_faq")
        q = query.lower()
        for key, answer in {
            "delivery": "Delivery estimates are shown in the order details.",
            "returns": "Returns are reviewed according to the store return policy.",
            "refund": "Refund requests are checked against the approved refund policy."
        }.items():
            if key in q: return {"topic": key, "answer": answer}
        return {"topic": "general", "answer": "Please contact support for help with this question."}
    def create_support_ticket(self, summary):
        self._maybe_fail("create_support_ticket")
        return {"ticket_id": "TKT-9001", "status": "created", "summary": summary}
