## business logic

def extract_data_from_images(image_urls: list[str], system_prompt: str, human_prompt: str, document_type: str, model: str):
    return [extract_data_from_image(url, system_prompt, human_prompt + f"\n this is image no: {i+1}", document_type, model) for i, url in enumerate(image_urls)]

def extract_data_from_image(url: str, system_prompt: str, human_prompt: str, document_type: str, model: str):
    return {
        "title": "This is the title",
        "fields": [
            {
                "filed_name": "address",
                "value": "this is the address"
            }
        ]
    } 
