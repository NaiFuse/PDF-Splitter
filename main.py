from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from PyPDF2 import PdfReader, PdfWriter
from io import BytesIO
import base64

app = FastAPI()

@app.post("/split-pdf/")
async def split_pdf(file: UploadFile = File(...), chunk_size: int = 25):
    content = await file.read()
    reader = PdfReader(BytesIO(content))
    total_pages = len(reader.pages)

    chunks = []

    for i in range(0, total_pages, chunk_size):
        writer = PdfWriter()
        for j in range(i, min(i + chunk_size, total_pages)):
            writer.add_page(reader.pages[j])
        buffer = BytesIO()
        writer.write(buffer)
        buffer.seek(0)
        b64 = base64.b64encode(buffer.read()).decode()
        chunks.append({
            "chunkIndex": i // chunk_size,
            "fileName": f"chunk_{i+1}-{min(i+chunk_size, total_pages)}.pdf",
            "data": b64
        })

    return JSONResponse(content=chunks)
