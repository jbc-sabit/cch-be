## business logic




# def extract_data_from_images(urls:list[str],system_promt:str,human_promt:str,model:str):
#     # return [
#     #     extract_data_from_image(url,system_promt,human_promt + f"\n this is image no: {i+1}",model) for i,url in enumerate(urls)
    
#     # ]
#     return [
#         extract_data_from_image(
#             url,
#             system_promt,
#             human_promt + f"\n this is image no: {i+1}",
#             model
#         )
#         for i, url in enumerate(urls)
#     ]


# def extract_data_from_image(url:str,system_promt:str,human_promt:str,model:str):
#     return {
#         "title": "This is the title",
#         "fields": [
#             {
#                 "filed_name": "address",
#                 "value": "this is the address"
#             }
#         ]
#     } 


from apps.checker.ai_services.graph import workflow


def extract_data_from_images( urls: list[str], system_prompt: str, human_prompt: str, model: str, document_type: str,):

    initial_state = {
        "image_urls": urls,
        "system_prompt": system_prompt,
        "human_prompt": human_prompt,
        "document_type": document_type,
        "model": model,
        "ocr_result": None,
    }

    try:
        result = workflow.invoke(initial_state)
        final_result = result["ocr_result"]
    except Exception as exc:
        raise RuntimeError(f"ai_services workflow execution failed: {exc}") from exc

    return final_result
