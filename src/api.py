import logging
from pathlib import Path
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from config import OLLAMA_API_URL, OUTPUT_DIR
from pipeline import run_pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

app = FastAPI(title="API de Geração de Documentação Guia de Projetos")

class GenerateRequest(BaseModel):
    github_url: HttpUrl
    model: str

@app.get("/models")
def list_models():
    try:
        response = requests.get(f"{OLLAMA_API_URL}/api/tags", timeout=10)
        response.raise_for_status()
        models = [m["name"] for m in response.json().get("models", [])]
        return {"models": models}
    except requests.RequestException as exc:
        raise HTTPException(status_code=503, detail=f"Erro ao consultar Ollama: {exc}")


@app.post("/generate")
def generate_docs(payload: GenerateRequest):
    repo_url = str(payload.github_url).rstrip("/")
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    model_dir = payload.model.replace(":", "_")

    logging.info(f"Gerando documentação para {repo_url} usando {payload.model}")
    run_pipeline([repo_url], [payload.model])

    output_path = Path(OUTPUT_DIR) / model_dir / repo_name
    if not output_path.exists():
        raise HTTPException(status_code=500, detail="Falha na geração dos documentos.")

    documents = {
        md_file.name: md_file.read_text(encoding="utf-8")
        for md_file in sorted(output_path.glob("*.md"))
    }

    return {
        "repository": repo_name,
        "model": payload.model,
        "output_dir": str(output_path),
        "documents": documents,
    }