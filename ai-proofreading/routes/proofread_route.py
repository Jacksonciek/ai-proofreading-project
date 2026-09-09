from flask import Blueprint, request, g, jsonify
import dataclasses
from services.proofreading import ProofreadService
from services.exporter import ExportService
from agents.preprocessor import Preprocessor
import error_types as err_t

proofread_routes = Blueprint("proofread", __name__)

@proofread_routes.route("/proofread/document", methods=["POST"])
def proofread_document():
    '''
        Performs proofreading for a batch of files. 
        
        Request parameters:
        
        :files: List of files
        :language (Optional[str]) : Language to proofread in. 
    '''
    try:
        request_files = request.files
        
        raw_files = request_files.getlist("files")
        language = request.form.get("language", "english").lower()

        fitz_docs = [Preprocessor.convert_request_file_to_pdf(file)
                        for file in raw_files]
        
        print("??")
             
        results_obj = ProofreadService.proofread_documents(fitz_docs, language)
        results_with_urls = ExportService.export_document_results_to_cloudinary(results_obj)
    
        return (
            jsonify({
                "status": "PROOF-OK",
                "message": "Successfully edited the following files",
                "response": results_with_urls,
            }),
            200
        )
    
    except err_t.BaseCodedError as e:
        return (
            jsonify({
                "status": e.e_code,
                "message": e.e_msg   
            }),
            400
        )
    
    except Exception as e:
        # raise e
        return (
            jsonify({
                "status": "PROOF-999",
                "message": str(e)   
            }),
            400
        )

@proofread_routes.route("/proofread/text", methods=["POST"])
def proofread_text():
    '''
        Proofreads text input from the user. 

        Request parameters:
        
        :text_input (str): Input to proofread.
        :language (Optional[str])  : Language to proofread in. 
        
        !TODO: Could maybe add chunking parameters 
                for easier tweaking.
    '''
    try:
        request_body = request.get_json()
        text_input = request_body["text_input"]
        lang = request_body.get("language", "english")

        results_obj = ProofreadService.proofread_text_objects(text_input, lang)
        results_json = [dataclasses.asdict(res) for res in results_obj]
        xlsx_url = ExportService.export_results_to_cloudinary(results_obj)

        response_payload = {
            "status": "PROOF-OK",
            "message": "Successfully edited text!",
            "response": results_json,
            "xlsx_url": xlsx_url
        }

        return jsonify(response_payload), 200

    except err_t.BaseCodedError as e:
        return (
            jsonify({
                "status": e.e_code,
                "message": e.e_msg   
            }),
            400
        )

    except Exception as e:
        return (
            jsonify({
                "status": "PROOF-9999",
                "message": str(e)   
            }),
            400
        )



    
