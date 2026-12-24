import json
import os
import time
import uuid
import base64
import mimetypes
import threading

from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HOST = "127.0.0.1"
PORT = 8000

OLLAMA_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL = "qwen2.5:3b"

COMFYUI_URL = "http://127.0.0.1:8188"

CHECKPOINT = "v1-5-pruned-emaonly-fp16.safetensors"

DEFAULT_WIDTH = 512
DEFAULT_HEIGHT = 768

DEFAULT_STEPS = 28
DEFAULT_CFG = 7.0
DEFAULT_SAMPLER = "dpmpp_2m"
DEFAULT_SCHEDULER = "karras"

GENERATION_TIMEOUT = 600

generation_lock = threading.Lock()


# ============================================================
# NEGATIVE PROMPT
# ============================================================

NEGATIVE_PROMPT = """
blurry, out of focus, low quality, low resolution,
pixelated, distorted face, deformed hands, extra fingers,
missing fingers, extra limbs, bad anatomy, bad proportions,
cropped head, cropped feet, incomplete body,
duplicate person, multiple people, watermark, logo,
text, illustration, cartoon, anime, painting, 3d render,
plastic skin, unnatural skin, oversaturated,
incorrect garment, incorrect embroidery, messy background,
adult model, mature appearance, heavy makeup,
revealing clothing, unnatural pose
"""


# ============================================================
# HTTP HELPERS
# ============================================================

def request_json(url, data=None, timeout=60):
    headers = {
        "Content-Type": "application/json"
    }

    payload = None

    if data is not None:
        payload = json.dumps(data).encode("utf-8")

    req = Request(
        url,
        data=payload,
        headers=headers
    )

    with urlopen(req, timeout=timeout) as response:
        return json.loads(
            response.read().decode("utf-8")
        )


def request_bytes(url, timeout=60):
    with urlopen(url, timeout=timeout) as response:
        return response.read()


def service_available(url):
    try:
        with urlopen(url, timeout=5) as response:
            return response.status == 200
    except Exception:
        return False


def image_to_base64(image_bytes, mime_type="image/png"):
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


# ============================================================
# OLLAMA TEXT GENERATION
# ============================================================

def generate_ollama_text(prompt):
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.5,
            "num_predict": 500
        }
    }

    result = request_json(
        f"{OLLAMA_URL}/api/generate",
        payload,
        timeout=180
    )

    return result.get("response", "").strip()


# ============================================================
# PRODUCT PROMPT BUILDER
# ============================================================

def build_image_prompt(product_prompt):
    product_prompt = str(product_prompt or "").strip()

    if not product_prompt:
        raise ValueError("Product prompt is required.")

    photography_prompt = """
Photorealistic professional textile fashion catalog photograph,
full body fashion photography, head to toe composition,
single model, entire garment visible,
natural facial features, natural skin texture,
realistic fabric texture, accurate garment construction,
detailed embroidery, natural fabric folds,
sharp focus, soft professional studio lighting,
elegant neutral studio background,
premium commercial clothing advertisement,
high quality ecommerce product photography,
natural confident standing pose,
balanced composition, realistic proportions.
"""

    return f"""
{product_prompt}

PRODUCT ACCURACY:
Keep the garment consistent with the supplied product description.
Preserve the original garment color, fabric, embroidery,
neckline, sleeves, border design and garment length.
Do not redesign the garment.
Do not add unnecessary accessories.

PHOTOGRAPHY:
{photography_prompt}
""".strip()


def build_negative_prompt(extra_negative=""):
    extra_negative = str(extra_negative or "").strip()

    if extra_negative:
        return NEGATIVE_PROMPT.strip() + ", " + extra_negative

    return NEGATIVE_PROMPT.strip()


# ============================================================
# COMFYUI TEXT TO IMAGE WORKFLOW
# ============================================================

def create_workflow(
    prompt,
    negative_prompt,
    width,
    height,
    steps,
    cfg,
    seed
):
    workflow = {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {
                "ckpt_name": CHECKPOINT
            }
        },

        "2": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "text": prompt,
                "clip": ["1", 1]
            }
        },

        "3": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "text": negative_prompt,
                "clip": ["1", 1]
            }
        },

        "4": {
            "class_type": "EmptyLatentImage",
            "inputs": {
                "width": width,
                "height": height,
                "batch_size": 1
            }
        },

        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": cfg,
                "sampler_name": DEFAULT_SAMPLER,
                "scheduler": DEFAULT_SCHEDULER,
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["4", 0]
            }
        },

        "6": {
            "class_type": "VAEDecode",
            "inputs": {
                "samples": ["5", 0],
                "vae": ["1", 2]
            }
        },

        "7": {
            "class_type": "SaveImage",
            "inputs": {
                "filename_prefix": "textile_catalog",
                "images": ["6", 0]
            }
        }
    }

    return workflow


# ============================================================
# COMFYUI IMAGE GENERATION
# ============================================================

def generate_comfy_image(
    prompt,
    width=DEFAULT_WIDTH,
    height=DEFAULT_HEIGHT,
    negative_prompt="",
    steps=DEFAULT_STEPS,
    cfg=DEFAULT_CFG
):
    seed = int(uuid.uuid4().int % (2**32))

    width = max(256, min(1024, int(width)))
    height = max(256, min(1024, int(height)))

    width = (width // 8) * 8
    height = (height // 8) * 8

    steps = max(10, min(50, int(steps)))
    cfg = max(1.0, min(15.0, float(cfg)))

    final_prompt = build_image_prompt(prompt)
    final_negative = build_negative_prompt(negative_prompt)

    workflow = create_workflow(
        prompt=final_prompt,
        negative_prompt=final_negative,
        width=width,
        height=height,
        steps=steps,
        cfg=cfg,
        seed=seed
    )

    print("\n========================================")
    print("GENERATING TEXTILE CATALOG IMAGE")
    print("========================================")
    print("Width:", width)
    print("Height:", height)
    print("Steps:", steps)
    print("Seed:", seed)
    print("\nPROMPT:")
    print(final_prompt)

    result = request_json(
        f"{COMFYUI_URL}/prompt",
        {
            "prompt": workflow,
            "client_id": str(uuid.uuid4())
        },
        timeout=60
    )

    prompt_id = result.get("prompt_id")

    if not prompt_id:
        raise RuntimeError(
            f"ComfyUI rejected the workflow: {result}"
        )

    print("ComfyUI Prompt ID:", prompt_id)

    start_time = time.time()

    while time.time() - start_time < GENERATION_TIMEOUT:

        history = request_json(
            f"{COMFYUI_URL}/history/{prompt_id}",
            timeout=30
        )

        if prompt_id in history:

            job = history[prompt_id]

            status = job.get("status", {})

            if status.get("status_str") == "error":
                raise RuntimeError(
                    f"ComfyUI generation error: {status}"
                )

            outputs = job.get("outputs", {})

            for node_output in outputs.values():

                images = node_output.get("images", [])

                if images:

                    image_info = images[0]

                    query = urlencode({
                        "filename": image_info["filename"],
                        "subfolder": image_info.get(
                            "subfolder", ""
                        ),
                        "type": image_info.get(
                            "type", "output"
                        )
                    })

                    image_bytes = request_bytes(
                        f"{COMFYUI_URL}/view?{query}"
                    )

                    filename = f"catalog_{uuid.uuid4().hex}.png"

                    output_path = OUTPUT_DIR / filename

                    output_path.write_bytes(image_bytes)

                    print("Image saved:", output_path)

                    return {
                        "success": True,
                        "image": image_to_base64(image_bytes),
                        "image_url": image_to_base64(image_bytes),
                        "filename": filename,
                        "seed": seed,
                        "prompt": final_prompt
                    }

        time.sleep(2)

    raise TimeoutError(
        "Image generation timed out. Check ComfyUI."
    )


# ============================================================
# HEALTH CHECK
# ============================================================

def get_health():
    ollama_status = service_available(
        f"{OLLAMA_URL}/api/tags"
    )

    comfyui_status = service_available(
        f"{COMFYUI_URL}/system_stats"
    )

    return {
        "status": "ok",
        "ollama": ollama_status,
        "comfyui": comfyui_status,
        "ollama_model": OLLAMA_MODEL,
        "checkpoint": CHECKPOINT
    }


# ============================================================
# HTTP SERVER
# ============================================================

class CatalogHandler(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(
            *args,
            directory=str(FRONTEND_DIR),
            **kwargs
        )

    def end_headers(self):
        self.send_header(
            "Access-Control-Allow-Origin", "*"
        )

        self.send_header(
            "Access-Control-Allow-Methods",
            "GET, POST, OPTIONS"
        )

        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type"
        )

        super().end_headers()

    def send_json(self, data, status=200):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json"
        )

        self.send_header(
            "Content-Length",
            str(len(response))
        )

        self.end_headers()
        self.wfile.write(response)

    def read_json(self):
        length = int(
            self.headers.get("Content-Length", 0)
        )

        if length == 0:
            return {}

        body = self.rfile.read(length)

        return json.loads(body.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):

        path = urlparse(self.path).path

        if path == "/health":
            self.send_json(get_health())
            return

        super().do_GET()

    def do_POST(self):

        path = urlparse(self.path).path

        try:
            data = self.read_json()

            # ----------------------------------------
            # OLLAMA TEXT GENERATION
            # ----------------------------------------

            if path == "/text":

                prompt = (
                    data.get("prompt")
                    or data.get("message")
                    or ""
                )

                if not prompt.strip():
                    raise ValueError(
                        "Prompt is required."
                    )

                text = generate_ollama_text(prompt)

                self.send_json({
                    "success": True,
                    "text": text,
                    "response": text
                })

                return

            # ----------------------------------------
            # COMFYUI IMAGE GENERATION
            # ----------------------------------------

            if path == "/generate":

                prompt = (
                    data.get("prompt")
                    or data.get("product_prompt")
                    or ""
                )

                width = data.get(
                    "width", DEFAULT_WIDTH
                )

                height = data.get(
                    "height", DEFAULT_HEIGHT
                )

                negative_prompt = data.get(
                    "negative_prompt", ""
                )

                steps = data.get(
                    "steps", DEFAULT_STEPS
                )

                cfg = data.get(
                    "cfg", DEFAULT_CFG
                )

                with generation_lock:

                    result = generate_comfy_image(
                        prompt=prompt,
                        width=width,
                        height=height,
                        negative_prompt=negative_prompt,
                        steps=steps,
                        cfg=cfg
                    )

                self.send_json(result)

                return

            self.send_json({
                "success": False,
                "error": "Endpoint not found"
            }, 404)

        except Exception as error:

            print("\nERROR:", str(error))

            self.send_json({
                "success": False,
                "error": str(error)
            }, 500)


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    print("\n========================================")
    print("TEXTILE CATALOG GENERATOR BACKEND")
    print("========================================")

    print(f"Backend: http://{HOST}:{PORT}")
    print(f"Ollama: {OLLAMA_URL}")
    print(f"Ollama Model: {OLLAMA_MODEL}")
    print(f"ComfyUI: {COMFYUI_URL}")
    print(f"Checkpoint: {CHECKPOINT}")
    print(f"Output Folder: {OUTPUT_DIR}")

    print("\nService Status:")
    print(json.dumps(get_health(), indent=4))

    print("\nBackend started successfully.")
    print("Press Ctrl+C to stop.\n")

    server = ThreadingHTTPServer(
        (HOST, PORT),
        CatalogHandler
    )

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nStopping backend...")

    finally:
        server.server_close()