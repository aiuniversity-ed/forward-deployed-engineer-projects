import time
from .config import AgentConfig
from .logger import StructuredLogger
from .tools import SupportTools, ToolError

class ProductionStyleAgent:
    """Deterministic teaching agent: bounded loop, bounded retries, safe failures and JSONL logs."""
    def __init__(self, tools=None, config=None, logger=None):
        self.tools = tools or SupportTools()
        self.config = config or AgentConfig()
        self.logger = logger or StructuredLogger(self.config.log_file)

    def _plan(self, message):
        """Return an ordered list of tool actions for the deterministic demo planner."""
        text = message.lower()
        actions = []
        has_order = any(token in text for token in ("ord-1042", "ord-2048", "order status", "where is my order"))
        if has_order:
            order_id = "ORD-2048" if "ord-2048" in text else "ORD-1042"
            actions.append(("get_order_status", {"order_id": order_id, "customer_verified": True}))
        if any(word in text for word in ("refund", "cancel", "change address")):
            actions.append(("human_review", {"reason": "Sensitive action requires human approval."}))
        elif any(word in text for word in ("delivery", "return", "faq", "policy")) and not has_order:
            actions.append(("search_faq", {"query": message}))
        if "ticket" in text or "support request" in text:
            actions.append(("create_support_ticket", {"summary": message}))
        if not actions:
            actions.append(("create_support_ticket", {"summary": message}))
        return actions

    def _execute(self, tool_name, args, run_id):
        if tool_name == "human_review":
            self.logger.log("human_escalation", run_id=run_id, reason=args["reason"], status="queued_for_review")
            return {"status": "needs_human_review", "message": "This request needs an authorized team member. I have queued it for review."}
        tool = getattr(self.tools, tool_name, None)
        if tool is None:
            self.logger.log("tool_blocked", run_id=run_id, tool=tool_name, reason="Unknown tool")
            return {"status": "blocked", "message": "This action is not available."}
        for attempt in range(1, self.config.max_retries + 2):
            self.logger.log("tool_attempt", run_id=run_id, tool=tool_name, attempt=attempt,
                            max_attempts=self.config.max_retries + 1, arguments=args)
            try:
                result = tool(**args)
                self.logger.log("tool_success", run_id=run_id, tool=tool_name, attempt=attempt, result=result)
                return {"status": "success", "result": result, "attempts": attempt}
            except PermissionError as exc:
                self.logger.log("tool_denied", run_id=run_id, tool=tool_name, attempt=attempt, error=str(exc))
                return {"status": "denied", "message": "I can't access that information without verification."}
            except ToolError as exc:
                retrying = attempt <= self.config.max_retries
                self.logger.log("tool_error", run_id=run_id, tool=tool_name, attempt=attempt,
                                error=str(exc), retrying=retrying)
                if retrying: time.sleep(self.config.retry_delay_seconds)
                else:
                    return {"status": "failed", "message": "The service is temporarily unavailable. Please try again later or contact support.", "attempts": attempt}
            except Exception as exc:
                self.logger.log("unexpected_error", run_id=run_id, tool=tool_name, attempt=attempt, error=repr(exc))
                return {"status": "failed", "message": "Something went wrong. I have not completed the action; please contact support.", "attempts": attempt}

    def run(self, message, run_id="demo-run"):
        self.logger.log("run_started", run_id=run_id, user_message=message)
        if not message.strip():
            result = {"status": "invalid_input", "answer": "Please enter a request."}
            self.logger.log("run_finished", run_id=run_id, status=result["status"])
            return result

        plan = self._plan(message)
        completed = []
        final_status = "success"
        for step, (tool_name, args) in enumerate(plan, start=1):
            if step > self.config.max_steps:
                final_status = "max_steps_reached"
                self.logger.log("max_steps_reached", run_id=run_id, max_steps=self.config.max_steps,
                                pending_actions=len(plan) - len(completed))
                break
            self.logger.log("agent_step", run_id=run_id, step=step, max_steps=self.config.max_steps,
                            planned_tool=tool_name)
            action = self._execute(tool_name, args, run_id)
            if action["status"] == "success":
                data = action["result"]
                if tool_name == "get_order_status":
                    answer = f"Order {data['order_id']} is {data['status'].lower()}. Estimated delivery: {data['estimated_delivery']}."
                elif tool_name == "search_faq":
                    answer = data["answer"]
                else:
                    answer = f"Support ticket {data['ticket_id']} has been created."
                completed.append(answer)
            elif action["status"] == "needs_human_review":
                completed.append(action["message"])
                final_status = "needs_human_review"
            else:
                completed.append(action["message"])
                final_status = action["status"]
                break  # Stop the plan safely after a failed/blocked action.

        if final_status == "max_steps_reached":
            answer = "I completed only part of the request within the allowed step limit. The remaining action was not run; please contact support."
        elif completed:
            answer = " ".join(completed)
        else:
            answer = "I couldn't safely complete this request. Please contact support."
        result = {"status": final_status, "answer": answer, "completed_actions": completed,
                  "planned_actions": len(plan), "steps_used": min(len(plan), self.config.max_steps)}
        self.logger.log("run_finished", run_id=run_id, status=result["status"],
                        steps_used=result["steps_used"], planned_actions=result["planned_actions"])
        return result

