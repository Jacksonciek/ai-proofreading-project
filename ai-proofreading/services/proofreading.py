import asyncio
import json 
import fitz
import dataclasses

from logging_config import cli_logger
from agents.preprocessor import Preprocessor
# Local Imports
import agents.proofread_llms as proof_llms

class ProofreadService:
    ''' 
        Singleton Class to manage proofreading.
        
        Does not have internal state.
    '''
    
    @staticmethod
    def proofread_text(user_text, lang: str = "english") -> list[dict]:
        '''
            Returns a JSON representation of 
            ParagraphResultChunk
        '''
        result : list[proof_llms.ParagraphChunkResult] = proof_llms.GrammarLinter.process_batch(user_text, lang)
        # result = proof_llms.GrammmarLinter.process_batch(user_text)
        
        result_json = [dataclasses.asdict(par_chunk) for par_chunk in result]
        return result_json

    @staticmethod
    def proofread_text_objects(user_text, language: str = "english") -> list[proof_llms.ParagraphChunkResult]:
        """Return a list of ParagraphChunkResult objects."""
        result: list[proof_llms.ParagraphChunkResult] = asyncio.run(
            proof_llms.GrammarLinter.aprocess_batch(user_text, language)
        )
        return result
        
    @staticmethod
    async def _aproofread_document(document: fitz.Document, lang: str = "english") -> list[dict]:
        # Preprocess document first
        
        # Async callback for preprocessing
        def _preprocess():
            # This block is synchronous
            preprocessor = Preprocessor()
            preprocessor.preprocess_document(document)
            return preprocessor.get_document_chunks()
        
        chunks = await asyncio.to_thread(_preprocess)
        cli_logger.info(f"Document paragraph chunks: {chunks}")
        # Batch async tasks for grammar analysis.
        # This does not need context
        grammar_tasks = []
        for chunk in chunks:
            grammar_tasks.append(proof_llms.GrammarLinter.aprocess_batch(chunk.get_raw_text(), lang))
        
        chunk_results : list[list[proof_llms.ParagraphChunkResult]] = list(await asyncio.gather(*grammar_tasks))
        
        # Flatten the chunked result
        flattened_chunks_list : list[proof_llms.ParagraphChunkResult] = []
        for chunk_result in chunk_results:
            flattened_chunks_list.extend(chunk_result)        
        
        # Turn into JSON compatible format
        jsonified_results = [dataclasses.asdict(chunk) for chunk in flattened_chunks_list] 
        return jsonified_results
    
    @staticmethod
    def _proofread_document(document: fitz.Document, lang: str = "english") -> list[dict]:
        # Preprocess document first
        preprocessor = Preprocessor()
        preprocessor.preprocess_document(document)
        chunks = preprocessor.get_document_chunks()
        cli_logger.info(f"Document paragraph chunks: {chunks}")
        # Batch async tasks for grammar analysis.
        # This does not need context
        chunk_results = []
        for chunk in chunks:
            chunk_results.append(proof_llms.GrammarLinter.process_batch(chunk.get_raw_text(), lang))
        
        # Flatten the chunked result
        flattened_chunks_list : list[proof_llms.ParagraphChunkResult] = []
        for chunk_result in chunk_results:
            flattened_chunks_list.extend(chunk_result)        
        
        # Turn into JSON compatible format
        jsonified_results = [dataclasses.asdict(chunk) for chunk in flattened_chunks_list] 
        return jsonified_results
    
    @staticmethod
    def proofread_documents(documents : list[fitz.Document], lang: str = "english") -> list[dict]:
        document_names = [document.name for document in documents]        
        
        document_results = [ProofreadService._proofread_document(doc, lang) for doc in documents]
        final_results = []
        for index, document_result in enumerate(document_results):
            final_results.append({
                "filename": document_names[index],
                "result": document_result
            })
            
        return final_results
    
    @staticmethod
    async def aproofread_documents(documents : list[fitz.Document], lang: str = "english") -> list[dict]:
        document_names = [document.name for document in documents]        
        
        tasks = [ProofreadService._aproofread_document(doc, lang) for doc in documents]
        document_results = await asyncio.gather(*tasks)
        cli_logger.info(document_names)
        final_results = []
        for index, document_result in enumerate(document_results):
            final_results.append({
                "filename": document_names[index],
                "result": document_result
            })
            
        return final_results

        
        
        