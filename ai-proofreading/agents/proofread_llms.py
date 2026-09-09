
from typing_extensions import override
from langchain_openai import ChatOpenAI
import dataclasses
from dataclasses import dataclass
import pydantic

from enum import Enum
from collections import deque
import time
import re

import langchain_core
from langchain_core.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
import typing

from .prompt_formats.prompt_format_getter import get_prompt_set
import config
import error_types as err_t
from logging_config import cli_logger
@dataclass(frozen=True)
class EscapeTokens:
    CHANGE_BEGIN: str = "<CHANGE>"
    CHANGE_END: str = "</CHANGE>"
    OLD_BEGIN: str = "<OLD>"
    OLD_END: str = "</OLD>"
    NEW_BEGIN: str = "<NEW>"
    NEW_END: str = "</NEW>"
    COMMENT_BEGIN: str = "<COMMENT>"
    COMMENT_END: str = "</COMMENT>"
        
ESCAPE_TOKENS = dataclasses.asdict(EscapeTokens())


##
#   ====================== THESE ARE LLM OUTPUT DATA MODELS =========================
##
class LLM_ParagraphResultChunk(pydantic.BaseModel):
    """
    Proofreading results for a single paragraph.
    """
    annotated_text: str = pydantic.Field(..., description="The input paragraph with annotated escape markers showing errors.  YOU MUST FILL THIS")
    # annotation_list: typing.List[Annotation] = pydantic.Field(..., description="List of identified grammatical or structural issues.")
    condensed_summary: str = pydantic.Field(default="", description="A short summary of the paragraph's content after correction. YOU MUST FILL THIS")

class GrammarResults(pydantic.BaseModel):
    """
    Proofreading results for an entire document.
    Each paragraph result chunk only consists of ONE paragraph.
    """
    result: typing.List[LLM_ParagraphResultChunk] = pydantic.Field(..., description="List of results, one for each paragraph.")

##
#   ====================== ACTUAL OUTPUT DATA MODELS =========================
##

@dataclass
class Annotation:
    """
    A single grammatical correction identified within a paragraph.
    """
    original_text: str 
    corrected_text: str 
    comments: str 
    
@dataclass
class ParagraphChunkResult:
    annotated_text: str
    annotation_list: list[Annotation]
    condensed_summary: str
    original_text: str
    edited_text: str
    
    
    @staticmethod
    def validate_annotation(raw_annotation: str, original_text: str) -> None:
        '''
            Validates annotation, and raises an error if the original text
            does not match the raw annotation when keeping the old text.
            
            Errors:
            
            :MalformedOutputError: When the annotated text has some inconsistencies
            with the original text.
        '''

    @staticmethod
    def _extract_annotations(raw_annotation: str) -> list[Annotation]:
        # Extract all of the <CHANGE> groups first
        pattern = (re.compile(r'<CHANGE type="(?P<change_type>[^"]*)">(?P<metadata>.*?)</CHANGE>',
                            re.MULTILINE | re.DOTALL))
        old_pattern = re.compile(fr"{EscapeTokens.OLD_BEGIN}(.*?){EscapeTokens.OLD_END}",
                                re.MULTILINE | re.DOTALL)
        new_pattern = re.compile(fr"{EscapeTokens.NEW_BEGIN}(.*?){EscapeTokens.NEW_END}",
                                re.MULTILINE | re.DOTALL)
        comment_pattern = re.compile(fr"{EscapeTokens.COMMENT_BEGIN}(.*?){EscapeTokens.COMMENT_END}",
                                    re.MULTILINE | re.DOTALL)
        matches = re.findall(pattern, raw_annotation)
        cli_logger.info(str(matches))

        annotations : deque[Annotation] = deque([])

        for match in re.finditer(pattern, raw_annotation):
            type = match.group("change_type")
            
            # Extract metadata
            inner = match.group("metadata")
            cli_logger.info("PATTERN: " + fr"{EscapeTokens.OLD_BEGIN}(.*?){EscapeTokens.OLD_END}")
            cli_logger.info(str(inner))
            
            if (not (old_match := re.search(old_pattern, inner))):
                raise err_t.MalformedOutputError()

            if (not (new_match := re.search(new_pattern, inner))):
                raise err_t.MalformedOutputError()
        
            if (not (comment_match := re.search(comment_pattern, inner))):
                raise err_t.MalformedOutputError()

            old_str, new_str, comment_str = (
                old_match.group(1), new_match.group(1), comment_match.group(1)
            )
            
            annotations.append(Annotation(old_str, new_str, comment_str))

        return list(annotations)
    
    @staticmethod
    def _fill_annotations(raw_annotation: str, annotations: list[Annotation], new=True) -> str:
        pattern = (re.compile(r'<CHANGE type="(?P<change_type>[^"]*)">(?P<metadata>.*?)</CHANGE>',
                            re.MULTILINE | re.DOTALL))
        
        
        if new:
            replacement_arr = deque(
                            list(map(lambda anno: anno.corrected_text, annotations))
                            ) 
        else:
            replacement_arr = deque(
                            list(map(lambda anno: anno.original_text, annotations))
                            )
        
        def replace_match(match: re.Match[str]) -> str:
            return replacement_arr.popleft()
    
        return re.sub(pattern, replace_match, raw_annotation)
        
    @staticmethod
    def from_llm_annotation(par_results: LLM_ParagraphResultChunk) -> "ParagraphChunkResult":
        raw_annotation = par_results.annotated_text
        annotations = ParagraphChunkResult._extract_annotations(par_results.annotated_text)
        edited_par = ParagraphChunkResult._fill_annotations(raw_annotation, annotations)
        original_text = ParagraphChunkResult._fill_annotations(raw_annotation, annotations, False)
        summary = par_results.condensed_summary
        
        return ParagraphChunkResult(par_results.annotated_text, annotations,
                                        summary, original_text, edited_par)
    
class GrammarLinter():
    '''
        Mainly to catch grammatical errors/typos within text, 
        and focuses on sentence level granularity. The granularity
        of the output is per paragraph.
    '''    
    
    @staticmethod
    def _construct_chain(lang: str):
        parser = PydanticOutputParser(pydantic_object=GrammarResults)
        
        prompt_set = get_prompt_set(lang)
        
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", prompt_set.GRAMMAR_SYS_PROMPT),
            ("user", prompt_set.GRAMMAR_USER_PROMPT),
        ])
                
        prompt_template = prompt_template.partial(
            **ESCAPE_TOKENS,
            OUTPUT_INSTRUCTIONS=parser.get_format_instructions()
        )
        
        return prompt_template | config.LLM_MODEL | parser 
        
    # Processes a chunk of text, cutting off at a paragraph level
    @staticmethod
    async def aprocess_batch(chunk: str, lang: str = 'english') -> list[ParagraphChunkResult]:
        
        chain = GrammarLinter._construct_chain(lang)
        
        start = time.perf_counter()
        paragraph_splits = chunk.split("\n")
        splits_filtered = [line for line in paragraph_splits if line.strip() != ""]      
        
        cli_logger.info(f"NUMBER OF PARAGRAPHS: {len(splits_filtered)}")
        cli_logger.info(f"Paragraph Splits: {splits_filtered}")
        
        retries = config.MAX_RETRIES
        success = False
        
        while not success:
            # Try to re-execute if fail
            try:
                res: GrammarResults = await chain.ainvoke({"TEXT_CONTENT": str(splits_filtered)})                
                success = True
            except Exception as e:
                retries -= 1
                if (retries == 0):
                    raise err_t.RetryError() from e
            
        end = time.perf_counter()
        cli_logger.info(f"[GRAMMAR LINTER] Batch took {end - start} s")
        
        # Filter for any chunks with whitespace annotations
        filtered_result = filter(
            lambda par_chunk: par_chunk.annotated_text.strip() != "",
            res.result)
        
        return list(map(ParagraphChunkResult.from_llm_annotation, filtered_result))
        
    # Processes a chunk of text, cutting off at a paragraph level
    @staticmethod
    def process_batch(chunk: str, lang: str = 'english') -> list[ParagraphChunkResult]:
        chain = GrammarLinter._construct_chain(lang)
        start = time.perf_counter()
        paragraph_splits = chunk.split("\n")
        splits_filtered = [line for line in paragraph_splits if line.strip() != ""]      
        
        cli_logger.info(f"NUMBER OF PARAGRAPHS: {len(splits_filtered)}")
        cli_logger.info(f"Paragraph Splits: {splits_filtered}")
        
        retries = config.MAX_RETRIES
        success = False
        
        while not success:
            # Try to re-execute if fail
            try:
                res: GrammarResults = chain.invoke({"TEXT_CONTENT": str(splits_filtered)})
                success = True
            except Exception as e:
                retries -= 1
                if (retries == 0):
                    raise err_t.RetryError() from e
            
        end = time.perf_counter()
        cli_logger.info(f"[GRAMMAR LINTER] Batch took {end - start} s")
        
        # Filter for any chunks with whitespace annotations
        filtered_result = filter(
            lambda par_chunk: par_chunk.annotated_text.strip() != "",
            res.result)
        
        return list(map(ParagraphChunkResult.from_llm_annotation, filtered_result))


