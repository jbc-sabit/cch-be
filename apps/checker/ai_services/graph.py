import os
import base64
import requests
from pathlib import Path
from typing import TypedDict, List, Optional
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel, Field
from PIL import Image, ImageOps
import io

import re
from urllib.parse import urlparse, parse_qs

load_dotenv()
gemini_api_key=os.getenv("GEMINI_API_KEY")

# ====================== STRUCTURED OUTPUT SCHEMA ======================
class FieldItem(BaseModel):
    field_name: str = Field(description="帳票に記載されている項目名")
    value: str = Field(description="画像中の入力値を一文字も省略・追加・変更せず完全転記する。住所は都道府県・市区町村・番地・建物名・部屋番号を含める。")

class OcrSchema(BaseModel):
    title: str = Field(description="Document title")
    fields: List[FieldItem] = Field(description="Extracted field-value pairs")


# ====================== UPDATED STATE ======================
class State(TypedDict):
    image_urls: List[str]           # Changed from single image_path
    system_prompt: str
    human_prompt: str
    document_type: str
    model: str                      # Dynamic model
    ocr_result: Optional[dict]      # Final result


# ====================== HELPERS function only for AWS S3  ======================
def download_image(url: str) -> bytes:
    """Download image from URL"""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.content



# # # ====================== HELPERS function only for both AWS S3 and Google Drive  ======================

# def _extract_drive_file_id(url: str) -> Optional[str]:
#     """Extract the file ID from a Google Drive share URL, if it is one."""
#     # Pattern 1: https://drive.google.com/file/d/<ID>/view?usp=...
#     match = re.search(r"/file/d/([a-zA-Z0-9_-]+)", url)
#     if match:
#         return match.group(1)

#     # Pattern 2: https://drive.google.com/open?id=<ID>  or ...uc?id=<ID>
#     parsed = urlparse(url)
#     if "drive.google.com" in parsed.netloc:
#         qs = parse_qs(parsed.query)
#         if "id" in qs:
#             return qs["id"][0]

#     return None


# def download_image(url: str) -> bytes:
#     """Download image from URL. Handles both direct links (e.g. S3)
#     and Google Drive share links (converted to direct-download links)."""

#     file_id = _extract_drive_file_id(url)

#     if file_id:
#         # Convert Drive share link -> direct download link
#         download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
#         session = requests.Session()
#         response = session.get(download_url, timeout=30)
#         response.raise_for_status()

#         # Large files trigger a "can't scan for viruses" confirmation page
#         # instead of the file itself. Detect and follow it.
#         if "text/html" in response.headers.get("Content-Type", ""):
#             confirm_match = re.search(r'confirm=([0-9A-Za-z_-]+)', response.text)
#             if confirm_match:
#                 confirm_token = confirm_match.group(1)
#                 download_url = (
#                     f"https://drive.google.com/uc?export=download"
#                     f"&confirm={confirm_token}&id={file_id}"
#                 )
#                 response = session.get(download_url, timeout=30)
#                 response.raise_for_status()
#             else:
#                 raise ValueError(
#                     f"Could not download Google Drive file (id={file_id}); "
#                     f"got HTML instead of image bytes. Check sharing permissions."
#                 )

#         content_type = response.headers.get("Content-Type", "")
#         if "image" not in content_type:
#             raise ValueError(
#                 f"Expected an image but got Content-Type='{content_type}' "
#                 f"for URL: {url}"
#             )

#         return response.content

#     # Not a Drive link (e.g. S3 or any other direct link) — download as-is
#     response = requests.get(url, timeout=30)
#     response.raise_for_status()
#     return response.content




def preprocess_image(image_bytes: bytes, max_dim: int = 2600) -> bytes:
    im = Image.open(io.BytesIO(image_bytes))
    im = ImageOps.exif_transpose(im)

    longer_side = max(im.size)
    if longer_side < max_dim:
        scale = max_dim / longer_side
        new_size = (int(im.width * scale), int(im.height * scale))
        im = im.resize(new_size, Image.LANCZOS)

    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


# ====================== COMMON OCR FUNCTION ======================
def gemini_ocr(state: State, image_url: str) -> dict:
    image_bytes = download_image(image_url)
    processed_bytes = preprocess_image(image_bytes)
    model=state["model"]
    system_prompt=state["system_prompt"]
    human_prompt=state["human_prompt"]
    

    encoded_image = base64.b64encode(processed_bytes).decode("utf-8")
    mime_type = "image/jpeg"

    # Dynamic model
    llm_model = ChatGoogleGenerativeAI(
        model=model,
        temperature=0,
        api_key= gemini_api_key,
        timeout=60,
    )

    structured_model = llm_model.with_structured_output(OcrSchema)

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=[
                {"type": "text", "text": human_prompt},
                {
                    "type": "image_url",
                    "image_url": f"data:{mime_type};base64,{encoded_image}",
                },
            ]
        ),
    ]

    response = structured_model.invoke(messages)
    return response.model_dump()


# ====================== INDIVIDUAL NODES ======================
def process_A(state: State):
    print("Processing Document Type A")
    
    image_urls=state["image_urls"]
    results = []

    for url in image_urls:
        result = gemini_ocr(state, url)
        results.append({"image_url": url, "result": result})
    return {"ocr_result": results}


def process_B(state: State):
    print("Processing Document Type B")
    results = []
    for url in state["image_urls"]:
        result = gemini_ocr(state, url)
        results.append({"image_url": url, "result": result})
    return {"ocr_result": results}


def process_C(state: State):
    print("Processing Document Type C")
    results = []
    for url in state["image_urls"]:
        result = gemini_ocr(state, url)
        results.append({"image_url": url, "result": result})
    return {"ocr_result": results}


# ====================== ROUTER ======================
def router(state: State):
    doc_type = state["document_type"]
    if doc_type == "電子同意書":
        return "process_A"
    elif doc_type == "B":
        return "process_B"
    elif doc_type == "C":
        return "process_C"
    else:
        return "process_A"  # fallback


# ====================== BUILD GRAPH ======================
graph = StateGraph(State)
graph.add_node("process_A", process_A)
graph.add_node("process_B", process_B)
graph.add_node("process_C", process_C)

graph.add_conditional_edges(
    START,
    router,
    {
        "process_A": "process_A",
        "process_B": "process_B",
        "process_C": "process_C",
    },
)

graph.add_edge("process_A", END)
graph.add_edge("process_B", END)
graph.add_edge("process_C", END)

workflow = graph.compile()




# IMAGE_URLS=["https://drive.google.com/file/d/1WFJv7OC0m4oltmVKpG9I3MSEUWLzdIEN/view?usp=drive_link","https://drive.google.com/file/d/178fg_Hn8ZBhcxlGCcQwlLuPwg9D8Aj55/view?usp=drive_link"]
# SYSTEM_PROMPT=SYSTEM_PROMPT
# HUMAN_PROMPT=HUMAN_PROMPT
# DOCUMENT_TYPE="電子同意書"
# MODEL="gemini-2.5-flash"

# initial_state = {
#     "image_urls": IMAGE_URLS,
#     "system_prompt": SYSTEM_PROMPT,
#     "human_prompt": HUMAN_PROMPT,
#     "document_type": DOCUMENT_TYPE,
#     "model": MODEL,
#     "ocr_result": None,
# }

# result = workflow.invoke(initial_state)
