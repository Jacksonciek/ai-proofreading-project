from enum import Enum
import logging_config as log

# Define Error Codes Here
class ReturnCodes(Enum):
    '''
        Defines error codes, and message for each error.
    '''
    OK = (0, "Success.")
    
    # Agent Errors: 1xxx
    CHUNK_ERROR = (1000, "Internal error in chunking, please use a smaller chunk size!")
    RETRY_ERROR = (1100, "Maximum amount of retries for agent hit!")
    MALFORMED_OUTPUT_ERROR = (1101, "Malformed output from AI Agent!")
    GENERIC_ERROR = (9999, "Internal server error!")    

class BaseCodedError(RuntimeError):
    '''
        Coded Exception Wrappers, used in conjunction
        with the ReturnCodes enum.
    '''
    ERROR_PREFIX = "PROOF"
    
    def __init__(self, *args, code: ReturnCodes = ReturnCodes.GENERIC_ERROR):
        self.e_code, self.e_msg = code.value
        super().__init__(*args)
        
        # log error at the time of creation
        log.cli_logger.error(str(self))

    def get_error_code(self) -> str:
        return f"[{self.ERROR_PREFIX}-{self.e_code}]"
    
    def __str__(self):
        return f"Error Message: {self.e_msg}. Detailed Info: {super().__str__()}"
    
class ChunkError(BaseCodedError):
    def __init__(self, *args):
        super().__init__(*args, code=ReturnCodes.CHUNK_ERROR)
        
class RetryError(BaseCodedError):
    def __init__(self, *args):
        super().__init__(*args, code=ReturnCodes.RETRY_ERROR)
        
class MalformedOutputError(BaseCodedError):
    def __init__(self, *args):
        super().__init__(*args, code=ReturnCodes.MALFORMED_OUTPUT_ERROR)