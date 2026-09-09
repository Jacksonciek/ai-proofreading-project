# Preprocess documents into textual represetnation first, and chunks based
# structural levels

# Also extract strucutral bindings and create a similar LaTeX formatting of
# document to be exported later.

import os
import fitz
import base64
from dataclasses import dataclass
import asyncio

import config

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel

import error_types as err_t

class DocumentChunk:
    
    def __init__(self, model:BaseChatModel):
        self.cumulative_toks : int = 0
        self.model = model
        self.max_tokens : int = model.max_tokens // 2
        self.max_paragraphs :int = config.PARAGRAPH_CHUNK_LIMIT
        self.paragraphs : list[str] = []
        
    def __repr__(self):
        para_briefs = [f"[{idx}]{para[:50]}..." for idx,para in enumerate(self.paragraphs)]
        return str(para_briefs)
        
    def can_add_paragraph(self, paragraph: str) -> bool:
        additional_tokens = self.model.get_num_tokens(paragraph)
        token_satisfied = (self.cumulative_toks + additional_tokens) <= self.max_tokens
        paragraph_satisfied = len(self.paragraphs) < self.max_paragraphs
        return token_satisfied and paragraph_satisfied
    
    def add_paragraph(self, paragraph: str) -> None:
        if (not self.can_add_paragraph(paragraph)):
            raise RuntimeError("ERROR: Cannot add more to chunk")
        self.paragraphs.append(paragraph)
        self.cumulative_toks += self.model.get_num_tokens(paragraph)
    
    def get_raw_text(self) -> str:
        return "\n\n".join(self.paragraphs)
        
    
class Preprocessor:
    '''
        Main preprocessing unit for documents. 
        
        Chunks documents into several chunks, with the granularity
        of a paragraph.
    '''

    def __init__(self):
        self.layout = None
        self.document_chunks = None
        self.model_image = config.GATED_LLM_MODEL
        pass
    
    @staticmethod
    def convert_request_file_to_pdf(file_storage):
        _, ext = os.path.splitext(file_storage.filename)
        ext = ext.lower()
        
        if (ext != ".pdf"):
            raise NotImplementedError(f"ERROR: Cannot handle {ext} yet!")

        return fitz.open(stream=file_storage.read(), filetype="pdf")
    
    
    def _build_image_prompt_and_message(self, imageb64):
        image_analysis_prompt = SystemMessage(
            content="""
            You are an expert in document text recognition.

            Your task is to extract the **full plain text** from the document image. 
            """
        )

        message = {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Extract the full text content from this document image. "
                        "Include both printed and handwritten text. "
                        "Return only plain text. Do not summarize, format, or explain anything."
                    ),
                },
                {
                    "type": "image",
                    "source_type": "base64",
                    "data": imageb64,
                    "mime_type": "image/png",
                },
            ],
        }
        return image_analysis_prompt, message

    def _extract_text_from_image(self, imageb64_reps: list) -> list:
        raw_text_list = []
        for imageb64 in imageb64_reps:
            image_analysis_prompt, message = self._build_image_prompt_and_message(imageb64)
            response = self.model_image.invoke([image_analysis_prompt, message]).content
            raw_text_list.append(response)
        return raw_text_list

    async def _aextract_text_from_image(self, imageb64_reps: list) -> list:
        tasks = []
        for imageb64 in imageb64_reps:
            image_analysis_prompt, message = self._build_image_prompt_and_message(imageb64)
            tasks.append(self.model_image.ainvoke([image_analysis_prompt, message]))
        ai_responses = await asyncio.gather(*tasks) 
        raw_text_list = [response.content for response in ai_responses]
        return raw_text_list
    
    def _extract_text(self, pdf_document) -> list[str]:
        '''
            Returns text content chunked by page.
        '''
        image_reps = []
        for page_num, page in enumerate(pdf_document):
            # Convert to image
            pix = page.get_pixmap(dpi=300)
            image_bytes = pix.tobytes("png")
            image_base64 = base64.b64encode(image_bytes).decode("utf-8")
            image_reps.append(image_base64)
            
        # !TODO: Fix Async behaviour
        # text_page_chunks = asyncio.run(self._aextract_text_from_image(image_reps))
        text_page_chunks = self._extract_text_from_image(image_reps)
        return text_page_chunks
    
    def _split_raw_text(self, text_page_chunks: list[str]) -> list[DocumentChunk]:
        '''
            Gather document chunked by page -> chunked based on paragraph granularity
            Returns the list of chunks
        '''
        
        chunks : list[DocumentChunk] = []
        
        doc_chunk = DocumentChunk(config.LLM_MODEL)
        
        for page_chunk in text_page_chunks:
            paragraphs = page_chunk.split("\n")
            for paragraph in paragraphs:
                # if paragraph is whitespace, skip
                if paragraph.strip() == "":
                    continue
                
                
                if not doc_chunk.can_add_paragraph(paragraph):
                    # Check if chunk is empty
                    if len(doc_chunk.paragraphs) == 0:
                        raise err_t.ChunkError("")
                   
                    chunks.append(doc_chunk)
                    doc_chunk = DocumentChunk(config.LLM_MODEL)
                    doc_chunk.add_paragraph(paragraph)
                    
                else:
                    doc_chunk.add_paragraph(paragraph)
                    
        # Add last one
        chunks.append(doc_chunk)
        return chunks
    
    def _extract_pdf_layout(self, pdf_document):
        '''
            Extracts document layout by embedding it into a
            LaTeX skeleton format.
        '''
        pass
    
    def preprocess_document(self, document:fitz.Document) -> None:
        '''
            Extract layout and raw text from document.
            
            Modifies:
            :self: initializes self.document_chunks and self.layout
        '''
        
        text_page_chunks = self._extract_text(document)
        self.document_chunks = self._split_raw_text(text_page_chunks) 
            
        
    # Getters
    def get_pdf_layout_format(self):
        if self.layout is None:
            raise RuntimeError("ERROR: Uninitialized layout")
        return self.layout
    
    def get_document_chunks(self) -> list[DocumentChunk]:
        if self.document_chunks is None:
            raise RuntimeError("ERROR: Uninitialized document!")
        return self.document_chunks
    

