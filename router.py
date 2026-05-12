# router.py 

# Decides which modules should run based on request type


from ANN import ANNModule
from logic import LogicModule
from CSP import CSPModule
from search import SearchModule
from response import ResponseBuilder


# ---------------- MODULE HOLDER ---------------- #

class Modules:

    def __init__(self):

        self.ann = None   # created only when needed
        self.logic = LogicModule()
        self.csp = CSPModule()
        self.search = SearchModule()
        self.response = ResponseBuilder()

    def get_ann(self):

        if self.ann is None:
            self.ann = ANNModule()

        return self.ann


# ---------------- ROUTER ---------------- #

class RequestRouter:

    def __init__(self, verbose=True):
        self.verbose = verbose
        self.modules = Modules()

    # which steps to run for each request type
    PIPELINES = {
        "Route_Request": ["search"],

        "Policy_Check": ["logic"],

        "Control_Allocation_Request": ["logic", "csp"],

        "Emergency_Response_Request": ["ann", "logic", "csp", "search"],

        "Integrated_City_Service_Request": ["ann", "logic", "csp", "search"]
    }

    # ---------------- MAIN FUNCTION ---------------- #

    def route(self, request):

        category = request.get("request_category", "Route_Request")
        steps = self.PIPELINES.get(category)

        if steps is None:
            return self._error(request, "Unknown request type")

        if self.verbose:
            self._print_start(category, steps)

        ann_result = None
        logic_result = None
        csp_result = None
        search_result = None

        # ---------------- RUN STEPS ---------------- #

        for step in steps:

            # ANN MODULE
            if step == "ann":

                if self.verbose:
                    print("\n Running AI Priority Check (ANN)")

                ann_result = self.modules.get_ann().predict(request)

                if self.verbose:
                    self.modules.get_ann().display_result(ann_result)

            # LOGIC MODULE
            elif step == "logic":

                if self.verbose:
                    print("\n Checking Rules (Logic Module)")

                logic_result = self.modules.logic.validate(request)

                if self.verbose:
                    self.modules.logic.display_result(logic_result)

                # stop if rejected for policy check
                if logic_result["status"] == "rejected" and category == "Policy_Check":

                    if self.verbose:
                        print("\nPipeline stopped: request rejected")

                    break

            # CSP MODULE
            elif step == "csp":

                if logic_result and logic_result["status"] == "rejected":

                    if self.verbose:
                        print("\nCSP skipped (request rejected)")

                    break

                if self.verbose:
                    print("\n Running Traffic Signal System (CSP)")

                csp_result = self.modules.csp.allocate(
                    request,
                    logic_result=logic_result,
                    ann_result=ann_result
                )

                if self.verbose:
                    self.modules.csp.display_result(csp_result)

            # SEARCH MODULE
            elif step == "search":

                if logic_result and logic_result["status"] == "rejected":

                    if self.verbose:
                        print("\nSearch skipped (request rejected)")

                    break

                if self.verbose:
                    print("\n Finding Route (Search Module)")

                search_result = self.modules.search.search(request)

                if self.verbose:
                    self.modules.search.display_result(search_result)

        # ---------------- FINAL RESPONSE ---------------- #

        result = self.modules.response.build(
            request,
            ann_result=ann_result,
            logic_result=logic_result,
            csp_result=csp_result,
            search_result=search_result
        )

        if self.verbose:
            self.modules.response.display(result)

        return result


    # ---------------- HELPERS ---------------- #

    def _print_start(self, category, steps):

        print("\n" + "=" * 60)
        print(" SMART CITY REQUEST SYSTEM")
        print("=" * 60)
        print("Request Type :", category)
        print("Steps        :", " -> ".join(steps))
        print("-" * 60)


    def _error(self, request, message):

        print("\nRouter Error:", message)

        return self.modules.response.build(
            request,
            logic_result={
                "status": "rejected",
                "kb_status": "Rejected",
                "kb_reason": message,
                "kb_authorized": [],
                "kb_allowed": [],
                "emergency_corridor": False
            }
        )


    def get_pipeline(self, category):
        return self.PIPELINES.get(category, [])