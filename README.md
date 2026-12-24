# AI-Powered Textile Catalog Generator

## Project Overview

The **AI-Powered Textile Catalog Generator** is an AI-based application designed to generate professional textile catalog images by placing clothing designs on AI-generated models.

The application helps textile businesses create realistic clothing catalog images for product presentation, marketing, and e-commerce purposes.

Users can provide garment descriptions, select a model category, and generate AI-powered fashion catalog images using locally running AI models.

## Key Features

- **AI Model Generation:** Generate images of models wearing textile products.
- **Text-to-Image Generation:** Create catalog images using written product descriptions.
- **Image-to-Image Generation:** Upload a garment reference image and generate a model wearing the garment.
- **Multiple Model Categories:** Generate images for boys, girls, men, and women.
- **Garment Preservation:** Maintain the original garment's design, colour, and appearance as closely as possible.
- **Professional Catalog Photography:** Generate realistic textile catalog images with studio-style lighting and presentation.
- **Local AI Processing:** Run image and text generation using locally installed AI models without depending on paid external AI APIs.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python |
| Text Generation | Ollama |
| Language Model | Qwen 2.5 3B |
| Image Generation | Stable Diffusion 1.5 |
| AI Workflow | ComfyUI |
| Image Processing | Pillow |
| HTTP Requests | Python Requests |

## System Architecture

The application uses three main components:

1. **Frontend:** Provides the user interface for entering garment descriptions, selecting model categories, and viewing generated images.
2. **Backend:** Handles frontend requests, communicates with AI services, and processes image generation requests.
3. **AI Services:**
   - Ollama generates and processes text prompts.
   - ComfyUI runs the Stable Diffusion model to generate catalog images.

## Project Structure

```text
CATALOG-GENERATOR/
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── models/
│
├── ComfyUI_windows_portable/
│
├── README.md
│
└── requirements.txt
```

*Note: The folder structure above represents the main project components. Actual filenames may vary.*

## AI Models Used

### 1. Ollama – Qwen 2.5 3B
Used for text processing and generating detailed prompts for textile catalog image generation.

### 2. Stable Diffusion 1.5
Used for generating realistic AI fashion catalog images.

### 3. ComfyUI
Provides the workflow for running Stable Diffusion locally and handling image generation requests.

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Ollama
- ComfyUI
- Stable Diffusion 1.5 checkpoint
- Git
- Compatible system hardware for local AI image generation

### Step 1: Clone the Repository

```bash
git clone https://github.com/aiintern004-pavithra/CATALOG-GENERATOR.git
```

### Step 2: Navigate to the Project

```bash
cd CATALOG-GENERATOR
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install requests pillow
```

### Step 5: Start Ollama

Install Ollama and download the required language model:

```bash
ollama pull qwen2.5:3b
```

Ensure Ollama is running locally on:

```text
http://127.0.0.1:11434
```

### Step 6: Start ComfyUI

Start the ComfyUI application and ensure the Stable Diffusion 1.5 checkpoint is available.

ComfyUI should be accessible at:

```text
http://127.0.0.1:8188
```

### Step 7: Start the Backend

From the project root directory, execute:

```bash
python -u -m backend.main
```

The application backend will be available at:

```text
http://127.0.0.1:8000
```

### Step 8: Open the Application

Open your browser and visit:

```text
http://127.0.0.1:8000
```

## Backend Endpoints

| Endpoint | Description |
|---|---|
| `/health` | Checks backend and AI service availability |
| `/text` | Handles AI text-generation requests |
| `/generate` | Handles AI image-generation requests |

## Image Generation Workflow

1. Open the Textile Catalog Generator application.
2. Enter the garment description.
3. Select the required model category.
4. Upload a garment reference image when required.
5. Submit the image-generation request.
6. The backend processes the request and communicates with ComfyUI.
7. Stable Diffusion generates the catalog image.
8. View the generated image in the application.

## Project Objective

The main objective of this project is to simplify textile catalog creation using locally running artificial intelligence models.

It aims to reduce the manual effort involved in fashion product photography and help textile businesses generate attractive product presentations.

## Future Enhancements

- Improve garment design and colour preservation.
- Enhance generated image quality and realism.
- Support additional clothing categories.
- Improve model pose and background customization.
- Add more advanced catalog customization features.

## Developer

**Project Name:** AI-Powered Textile Catalog Generator

**Repository:** [CATALOG-GENERATOR](https://github.com/aiintern004-pavithra/CATALOG-GENERATOR)

**Development Focus:** AI-powered textile catalog image generation using local AI models.

---

*This project is developed to explore and demonstrate the practical application of artificial intelligence in the textile and fashion industry.*
