from __future__ import annotations

import io
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment
import cloudinary.uploader

from .proofreading import ProofreadService
import agents.proofread_llms as proof_llms

from logging_config import cli_logger

class ExportService:
    """Utility class for exporting proofreading results."""

    @staticmethod
    def _build_workbook(results: list[proof_llms.ParagraphChunkResult]) -> Workbook:
        wb = Workbook()
        ws = wb.active
        ws.append(["Annotated", "Original", "Corrected", "Summary", "Annotations"])

        wrap_alignment = Alignment(wrap_text=True, vertical="top")

        # Hardcoded column widths (adjust as needed)
        hardcoded_widths = [120, 120, 120, 120, 120]
        for i, width in enumerate(hardcoded_widths, start=1):
            col_letter = get_column_letter(i)
            ws.column_dimensions[col_letter].width = width

        for res in results:
            annotation_desc = ('\n' + "=" * 40 + '\n').join(
                f"Original:\n {anno.original_text} \n Corrected:\n{anno.corrected_text}\n Comment:\n ({anno.comments})"
                for anno in res.annotation_list
            )
            row_data = [
                res.annotated_text,
                res.original_text,
                res.edited_text,
                res.condensed_summary,
                annotation_desc,
            ]
            ws.append(row_data)

            # Apply text wrap to the last appended row
            for col_idx, _ in enumerate(row_data, start=1):
                ws.cell(row=ws.max_row, column=col_idx).alignment = wrap_alignment
            
        return wb

    @staticmethod
    def export_results_to_xlsx(results: list[proof_llms.ParagraphChunkResult]) -> bytes:
        wb = ExportService._build_workbook(results)
        stream = io.BytesIO()
        wb.save(stream)
        stream.seek(0)
        return stream.read()

    @staticmethod
    def export_text_to_xlsx(text_input: str) -> bytes:
        results = ProofreadService.proofread_text_objects(text_input)
        return ExportService.export_results_to_xlsx(results)

    @staticmethod
    def export_results_to_cloudinary(results: list[proof_llms.ParagraphChunkResult]) -> str:
        """Upload XLSX built from results to Cloudinary and return the URL."""
        xlsx_bytes = ExportService.export_results_to_xlsx(results)
        upload_res = cloudinary.uploader.upload(
            io.BytesIO(xlsx_bytes),
            resource_type="raw",
            format="xlsx",
        )
        return upload_res.get("secure_url")

    @staticmethod
    def export_text_to_cloudinary(text_input: str) -> str:
        results = ProofreadService.proofread_text_objects(text_input)
        return ExportService.export_results_to_cloudinary(results)
    
    @staticmethod
    def _dict_to_result(res_dict: dict) -> proof_llms.ParagraphChunkResult:
        """Convert a dict representation into a ParagraphChunkResult object."""
        annotations = [proof_llms.Annotation(**a) for a in res_dict["annotation_list"]]
        chunk = proof_llms.ParagraphChunkResult(
            annotated_text=res_dict["annotated_text"],
            annotation_list=annotations,
            original_text=res_dict.get("original_text", ""),
            condensed_summary=res_dict.get("condensed_summary", ""),
            edited_text=res_dict.get("edited_text", ""),
        )
        
        cli_logger.info(f"EXPORT CHUNK: {str(chunk)}")
        return chunk 

    @staticmethod
    def export_json_results_to_cloudinary(results_json: list[dict]) -> str:
        """Upload XLSX from a JSON list of results to Cloudinary."""
        results_obj = [ExportService._dict_to_result(r) for r in results_json]
        return ExportService.export_results_to_cloudinary(results_obj)

    @staticmethod
    def export_document_results_to_cloudinary(document_results: list[dict]) -> list[dict]:
        """Attach Cloudinary URLs for each document result."""
        for doc in document_results:
            doc["xlsx_url"] = ExportService.export_json_results_to_cloudinary(doc["result"])
        return document_results