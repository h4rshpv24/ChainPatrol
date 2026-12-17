class BlockTracker:

    def __init__(self):
        self.expected_block = 1

    def accept_block(self, block_num):

        if block_num != self.expected_block:
            return "UNEXPECTED BLOCK"

        self.expected_block += 1

        return "ACCEPTED"
