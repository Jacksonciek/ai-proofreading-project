import pydantic
from langchain_core.runnables import Runnable
from langchain_core.language_models.chat_models import BaseChatModel
from asyncio import Semaphore
from langchain_openai import ChatOpenAI

LLM_RATE_LIMIT = 1

class RateLimitedLLM(BaseChatModel):    
    #
    llm: BaseChatModel = pydantic.Field(...)
    
    # Semaphore counter for limiting async access
    sem: Semaphore = pydantic.Field(...)
    
    def __init__(self, llm: BaseChatModel):
        self.llm = llm
        self.sem = Semaphore(LLM_RATE_LIMIT)
    
    @property
    def _llm_type(self):
        return self.llm._llm_type
        
    def _generate(self, messages, stop = None, run_manager = None, **kwargs):
        return super()._generate(messages, stop, run_manager, **kwargs)
        
    def __getattr__(self, name):
        # Delegate attribute access to the wrapped LLM
        return getattr(self.llm, name)
        
    def invoke(self, input, config = None, **kwargs):
        return self.llm.invoke(input, config, **kwargs)
        
    async def ainvoke(self, input, config = None, **kwargs):
        async with self.sem:
            return await self.llm.ainvoke(input, config, **kwargs)
