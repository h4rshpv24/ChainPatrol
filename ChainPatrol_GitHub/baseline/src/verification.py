from trailer import verify_trailer
from block_tracker import BlockTracker


class BlockVerifier:

    def __init__(self, flow_id):
        self.flow_id = flow_id
        self.tracker = BlockTracker()
        self.reason = ""

    def verify(self, trailer, data):

        if trailer is None or len(trailer) != 4:
            self.reason = "Incomplete trailer"
            return "UNDECODABLE"

        if not verify_trailer(trailer, data):
            self.reason = "Integrity mismatch"
            return "ATTACKED"

        if trailer[1] != self.flow_id:
            self.reason = "Incorrect FlowID"
            return "ATTACKED"

        result = self.tracker.accept_block(trailer[0])

        if result != "ACCEPTED":
            self.reason = "Unexpected BlockNum"
            return "ATTACKED"

        self.reason = "All checks passed"
        return "RECOVERED"
