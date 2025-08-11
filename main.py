from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse
import subprocess
import uuid
import os

app = FastAPI(title="Audio Trimming API", version="1.0")

@app.post("/trim")
async def trim_audio(file: UploadFile = File(...)):
    try:
        os.makedirs("tmp",exist_ok=True)
        
        # Generate temporary file paths
        input_ext = os.path.splitext(file.filename)[1] or ".mp3"
        input_path = f"/tmp/{uuid.uuid4()}{input_ext}"
        output_path = f"/tmp/{uuid.uuid4()}_trimmed{input_ext}"

        # Save uploaded file to temp
        with open(input_path, "wb") as f:
            f.write(await file.read())

        # Run FFmpeg to trim first 2 minutes (120 sec)
        subprocess.run([
            "ffmpeg", "-y", "-i", input_path, "-t", "120",
            "-acodec", "copy", output_path
        ], check=True)

        # Return the trimmed file
        return FileResponse(
            output_path,
            filename=f"trimmed{input_ext}",
            media_type="audio/mpeg"
        )

    except subprocess.CalledProcessError:
        return JSONResponse(
            status_code=500,
            content={"error": "Error while trimming audio"}
        )
    finally:
        # Cleanup temp files
        for path in [input_path, output_path]:
            if os.path.exists(path):
                os.remove(path)
