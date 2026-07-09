## business logic

def extract_data_from_images(urls:list[str],system_promt:str,human_promt:str,model:str):
    return [extract_data_from_image(url,system_promt,human_promt + f"\n this is image no: {i+1}",model) for i,url in enumerate(urls)]

def extract_data_from_image(url:str,system_promt:str,human_promt:str,model:str):
    return {
        "title": "This is the title",
        "fields": [
            {
                "filed_name": "address",
                "value": "this is the address"
            }
        ]
    } 
