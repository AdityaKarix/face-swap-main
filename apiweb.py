from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from face2face import Face2Face
from pathlib import Path
import uuid
import cv2

app = FastAPI()

# Load model once
f2f_model = Face2Face(device_id=None)


def save_image(img, path: Path):
    cv2.imwrite(str(path), img)


# ============================
#   WEB UI PAGE
# ============================
@app.get("/", response_class=HTMLResponse)
async def webpage():
    return """
    <html>
    <head>
        <title>Face Swap Web</title>
        <style>
            body { font-family: Arial; background:#f7f7f7; padding: 40px; }
            .box { background:white; padding:25px; width:430px; margin:auto; border-radius:10px; box-shadow:0 0 10px #ccc; }
            input { padding:10px; margin:10px 0; width:100%; }
            button { padding:12px; background:blue; color:white; border:none; border-radius:5px; width:100%; font-size:16px; }
            button:hover { background:darkblue; cursor:pointer; }
            img { margin-top:20px; width:350px; border-radius:10px; }
        </style>
    </head>
    <body>
        <div class="box">
            <h2>Face Swap (Web)</h2>
            <form id="upload-form" enctype="multipart/form-data">
                <label>Source Face</label>
                <input type="file" name="source_face" required>

                <label>Target Image</label>
                <input type="file" name="target_image" required>

                <button type="button" onclick="upload()">Swap Faces</button>
            </form>

            <div id="result"></div>
        </div>

        <script>
            function upload() {
                var form = document.getElementById("upload-form");
                var data = new FormData(form);

                fetch("/swap", {
                    method: "POST",
                    body: data
                })
                .then(response => response.blob())
                .then(imageBlob => {
                    const imgURL = URL.createObjectURL(imageBlob);
                    document.getElementById("result").innerHTML =
                        "<h3>Result:</h3><img src='" + imgURL + "' />";
                })
                .catch(err => alert("Error: " + err));
            }
        </script>
    </body>
    </html>
    """


# ============================
#  API ENDPOINT (USED BY WEB)
# ============================
@app.post("/swap")
async def swap_faces(
    source_face: UploadFile = File(...),
    target_image: UploadFile = File(...)
):
    session_id = uuid.uuid4().hex

    src_path = Path(f"src_{session_id}.png")
    tgt_path = Path(f"tgt_{session_id}.png")
    out_path = Path(f"out_{session_id}.jpg")

    src_path.write_bytes(await source_face.read())
    tgt_path.write_bytes(await target_image.read())

    result = f2f_model.swap_img_to_img(str(src_path), str(tgt_path))

    try:
        img = result.get_result()
    except:
        img = result

    save_image(img, out_path)

    return FileResponse(out_path, media_type="image/jpeg")
