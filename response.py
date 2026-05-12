#response.py

#Takes outputs from ANN, Logic, CSP, and Search modules and creates a clean final system response


from dataclasses import dataclass
from datetime import datetime


# ---------------- FINAL RESPONSE STRUCTURE ---------------- #

@dataclass
class FinalResponse:

    request_id: str
    pipeline: str
    validation_ok: bool
    validation_errors: list

    ann_priority: str = None
    ann_probabilities: dict = None

    kb_status: str = None
    kb_reason: str = None
    kb_authorized: list = None
    kb_allowed: list = None
    emergency_corridor: bool = None

    csp_plan: dict = None
    route: dict = None

    decision_message: str = ""
    processing_time_ms: float = 0.0


# ---------------- RESPONSE FORMATTER ---------------- #

class FinalResponseLayer:

    def format(self, resp: FinalResponse):

        width = 65
        output = []

        output.append("═" * width)
        output.append(" SMART CITY TRAFFIC & EMERGENCY SYSTEM")
        output.append(" FINAL RESPONSE")
        output.append("═" * width)

        output.append(f"Request ID : {resp.request_id}")
        output.append(f"Pipeline   : {resp.pipeline}")
        output.append(f"Time (ms)  : {resp.processing_time_ms}")
        output.append(f"Time Stamp : {datetime.now()}")
        output.append("-" * width)

        # ---------------- Validation ---------------- #

        if not resp.validation_ok:
            output.append("VALIDATION FAILED")

            for err in resp.validation_errors:
                output.append(" - " + err)

            output.append("═" * width)
            return "\n".join(output)

        output.append("VALIDATION OK")

        # ---------------- ANN ---------------- #

        if resp.ann_priority:

            output.append("\nANN RESULT")
            output.append("Priority : " + str(resp.ann_priority))

            if resp.ann_probabilities:

                output.append("Probabilities:")

                for key, value in resp.ann_probabilities.items():
                    bar = "#" * int(value * 20)
                    output.append(f" {key}: {value:.2f} {bar}")

        # ---------------- LOGIC ---------------- #

        if resp.kb_status:

            output.append("\nPOLICY CHECK")

            output.append("Status : " + str(resp.kb_status))
            output.append("Reason : " + str(resp.kb_reason))

            if resp.kb_authorized:
                output.append("Authorized : " + str(resp.kb_authorized))

            if resp.kb_allowed:
                output.append("Allowed : " + str(resp.kb_allowed))

            if resp.emergency_corridor is not None:
                output.append("Emergency Route : " + str(resp.emergency_corridor))

        # ---------------- CSP ---------------- #

        if resp.csp_plan is not None:

            output.append("\nSIGNAL PLAN")

            if resp.csp_plan:

                for signal, phase in resp.csp_plan.items():
                    output.append(signal + " -> " + str(phase))

            else:
                output.append("No signal plan available")

        # ---------------- ROUTE ---------------- #

        if resp.route:

            output.append("\nROUTE INFO")

            if resp.route.get("found"):

                path = resp.route.get("path_names", resp.route.get("path", []))

                output.append("Algorithm : " + str(resp.route.get("algorithm")))
                output.append("Path      : " + " -> ".join(path))

                cost = resp.route.get("total_cost", resp.route.get("cost", 0))
                output.append("Cost      : " + str(cost))

            else:
                output.append("No route found")

        # ---------------- FINAL DECISION ---------------- #

        output.append("\n" + "-" * width)
        output.append("DECISION")
        output.append(resp.decision_message)
        output.append("═" * width)

        return "\n".join(output)


# ---------------- RESPONSE BUILDER ---------------- #

class ResponseBuilder:

    def build(self, request, ann_result=None, logic_result=None,
              csp_result=None, search_result=None):

        req_id = request.get("request_id", "N/A")
        category = request.get("request_category", "Route_Request")

        # simple pipeline string
        pipeline = []

        if ann_result:
            pipeline.append("ANN")
        if logic_result:
            pipeline.append("LOGIC")
        if csp_result:
            pipeline.append("CSP")
        if search_result:
            pipeline.append("SEARCH")

        if not pipeline:
            pipeline.append(category)

        pipeline = " -> ".join(pipeline)

        # simple status decision
        status = "approved"

        if logic_result and logic_result.get("status") == "rejected":
            status = "rejected"

        if csp_result and csp_result.get("status") == "failed":
            status = "partial"

        if search_result and not search_result.get("found", False):
            status = "no_route"

        # build response object
        resp = FinalResponse(
            request_id=req_id,
            pipeline=pipeline,
            validation_ok=True,
            validation_errors=[]
        )

        # ANN
        if ann_result:
            resp.ann_priority = ann_result.get("ann_priority")
            resp.ann_probabilities = ann_result.get("ann_probabilities")

        # LOGIC
        if logic_result:
            resp.kb_status = logic_result.get("kb_status")
            resp.kb_reason = logic_result.get("kb_reason")
            resp.kb_authorized = logic_result.get("kb_authorized", [])
            resp.kb_allowed = logic_result.get("kb_allowed", [])
            resp.emergency_corridor = logic_result.get("emergency_corridor", False)

        # CSP
        if csp_result:
            resp.csp_plan = csp_result.get("csp_plan", {})

        # ROUTE
        if search_result:
            resp.route = search_result

        # ---------------- Decision Message ---------------- #

        msg = []

        if status == "rejected":
            msg.append("Request rejected due to policy rules.")

        else:

            if resp.ann_priority:
                msg.append("Priority: " + str(resp.ann_priority))

            if resp.kb_status:
                msg.append("Policy: " + str(resp.kb_status))

            if resp.csp_plan:
                msg.append("Signal plan created")

            if resp.route and resp.route.get("found"):
                msg.append("Route found successfully")
            else:
                msg.append("No route available")

        resp.decision_message = " | ".join(msg)

        return {
            "request_id": req_id,
            "request_category": category,
            "status": status,
            "final_response": resp
        }

    def display(self, response):
        layer = FinalResponseLayer()
        print("\n" + layer.format(response["final_response"]))