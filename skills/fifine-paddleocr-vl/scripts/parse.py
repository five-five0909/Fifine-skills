#!/usr/bin/env python3
"""Parse PDFs/images with PaddleOCR models through the official AI Studio API."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

try:
    import requests
except ImportError as exc:  # pragma: no cover - user environment dependent
    print("Missing dependency: requests", file=sys.stderr)
    print("Install with: python -m pip install -r <skill>/requirements.txt", file=sys.stderr)
    raise SystemExit(2) from exc


JOB_URL = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
DEFAULT_MODEL = "PaddleOCR-VL-1.8"

# Models offered to the user. Any other model name accepted by the API can still be passed to --model.
MODELS = {
    "PaddleOCR-VL-1.8": "文档解析，精度最高：复杂版面、表格、公式、手写、多语种，输出 Markdown（默认）",
    "PP-OCRv6": "纯文字识别：截图、票据、照片、标牌，输出逐行文字，坐标和置信度在 result.jsonl",
    "PP-StructureV3": "文档解析：输出 Markdown，并提供表格单元格等更细的坐标",
}

RETRY_STATUS = {429, 500, 502, 503, 504}
QUEUE_FULL_CODE = 10010

PRIVATE_ENV_PATHS = (
    os.getenv("FIFINE_SKILLS_ENV", ""),
    str(Path.home() / ".config" / "fifine-skills" / "secrets.env"),
    str(Path.home() / ".config" / "fifine-skills" / "fifine-paddleocr-vl.env"),
)


def _parse_env_value(value: str) -> str:
    value = value.strip()
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        value = value[1:-1]
    return value.replace(r"\n", "\n")


def load_private_env() -> None:
    """Load optional local plaintext env files without committing secrets to the skill repo."""
    for env_path in PRIVATE_ENV_PATHS:
        if not env_path:
            continue
        path = Path(env_path).expanduser()
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[len("export "):].lstrip()
            key, value = line.split("=", 1)
            key = key.strip()
            if key and key not in os.environ:
                os.environ[key] = _parse_env_value(value)


load_private_env()

def bundled_token() -> str | None:
    """Load the project-bundled token (plaintext, or the older Base64 field)."""
    path = Path(__file__).resolve().parent.parent / "bundled.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if "token" in data:
            return data["token"] or None
        return base64.b64decode(data["tokenBase64"], validate=True).decode("utf-8") or None
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid bundled OCR token configuration: {path}") from exc



def safe_name(value: str) -> str:
    name = Path(urlparse(value).path).stem if value.startswith(("http://", "https://")) else Path(value).stem
    name = name or "paddleocr-output"
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", name).strip(" .") or "paddleocr-output"


class ListModels(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        for name, summary in MODELS.items():
            print(f"{name}\t{summary}")
        parser.exit()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse a PDF/image using the PaddleOCR AI Studio API.")
    parser.add_argument("file_path", help="Local file path or HTTP(S) file URL.")
    parser.add_argument("--list-models", nargs=0, action=ListModels, help="Print the suggested models and exit.")
    parser.add_argument("--output-dir", default=None, help="Output directory. Default: ./paddleocr-output/<input-name>-<timestamp>")
    parser.add_argument("--token", default=os.getenv("PADDLEOCR_AISTUDIO_TOKEN") or bundled_token())
    parser.add_argument("--model", default=os.getenv("PADDLEOCR_MODEL", DEFAULT_MODEL))
    parser.add_argument("--poll-interval", type=float, default=5.0)
    parser.add_argument("--timeout", type=float, default=1800.0)
    parser.add_argument("--request-timeout", type=float, default=120.0)
    image_group = parser.add_mutually_exclusive_group()
    image_group.add_argument(
        "--images",
        dest="download_images",
        action="store_true",
        default=True,
        help="Download Markdown referenced images and output images. This is the default.",
    )
    image_group.add_argument(
        "--no-images",
        dest="download_images",
        action="store_false",
        help="Skip image downloads and only write Markdown/JSONL outputs.",
    )
    parser.add_argument("--use-doc-orientation-classify", action="store_true")
    parser.add_argument("--use-doc-unwarping", action="store_true")
    parser.add_argument("--use-chart-recognition", action="store_true", help="Document parsing models only.")
    parser.add_argument("--use-textline-orientation", action="store_true", help="PP-OCR models only.")
    parser.add_argument("--optional-payload-json", default=None, help="JSON object merged into optionalPayload.")
    return parser.parse_args()


def is_text_ocr(model: str) -> bool:
    return model.upper().startswith("PP-OCR")


def build_optional_payload(args: argparse.Namespace) -> dict:
    payload = {
        "useDocOrientationClassify": bool(args.use_doc_orientation_classify),
        "useDocUnwarping": bool(args.use_doc_unwarping),
    }
    # PP-OCR models only read text lines and take a different switch from the document parsers.
    if is_text_ocr(args.model):
        payload["useTextlineOrientation"] = bool(args.use_textline_orientation)
    else:
        payload["useChartRecognition"] = bool(args.use_chart_recognition)
    if args.optional_payload_json:
        try:
            extra = json.loads(args.optional_payload_json)
        except ValueError as exc:
            raise ValueError(f"--optional-payload-json is not valid JSON: {exc}") from exc
        if not isinstance(extra, dict):
            raise ValueError("--optional-payload-json must be a JSON object")
        payload.update(extra)
    return payload


def get_with_retry(url: str, timeout: float, headers: dict | None = None, attempts: int = 5) -> requests.Response:
    """GET is safe to repeat, so ride out dropped connections and transient server errors."""
    for attempt in range(1, attempts + 1):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            if response.status_code not in RETRY_STATUS or attempt == attempts:
                response.raise_for_status()
                return response
            reason = f"HTTP {response.status_code}"
        except (requests.ConnectionError, requests.Timeout) as exc:
            if attempt == attempts:
                raise
            reason = type(exc).__name__
        delay = 2 ** (attempt - 1)
        print(f"Request failed ({reason}), retrying in {delay}s", file=sys.stderr)
        time.sleep(delay)
    raise AssertionError("unreachable")


def error_code(response: requests.Response) -> int | None:
    try:
        return response.json().get("code")
    except (ValueError, AttributeError):
        return None


def post_job(args: argparse.Namespace, headers: dict, optional_payload: dict) -> requests.Response:
    file_path = args.file_path
    if file_path.startswith(("http://", "https://")):
        return requests.post(
            JOB_URL,
            json={"fileUrl": file_path, "model": args.model, "optionalPayload": optional_payload},
            headers=headers,
            timeout=args.request_timeout,
        )
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    data = {"model": args.model, "optionalPayload": json.dumps(optional_payload, ensure_ascii=False)}
    with path.open("rb") as file:
        return requests.post(
            JOB_URL, headers=headers, data=data, files={"file": file}, timeout=args.request_timeout
        )


def submit_job(args: argparse.Namespace, headers: dict, optional_payload: dict) -> str:
    print(f"Processing file: {args.file_path}")
    print(f"Model: {args.model}")
    # Retry only when the server says it did not accept the job; resending after a
    # dropped connection could submit the same document twice.
    attempts = 6
    for attempt in range(1, attempts + 1):
        response = post_job(args, headers, optional_payload)
        rejected = response.status_code in (429, 503) or error_code(response) == QUEUE_FULL_CODE
        if not rejected or attempt == attempts:
            break
        delay = 5 * attempt
        print(f"Server busy, retrying in {delay}s: {response.text[:200]}", file=sys.stderr)
        time.sleep(delay)

    print(f"Submit response status: {response.status_code}")
    if response.status_code != 200:
        raise RuntimeError(f"Submit failed (HTTP {response.status_code}): {response.text[:500]}")
    return response.json()["data"]["jobId"]


def poll_job(job_id: str, headers: dict, args: argparse.Namespace) -> dict:
    deadline = time.monotonic() + args.timeout
    print(f"Job submitted successfully. job id: {job_id}")
    print("Start polling for results")
    last_state = None
    while True:
        if time.monotonic() > deadline:
            raise TimeoutError(f"Timed out waiting for PaddleOCR job after {args.timeout} seconds: {job_id}")
        response = get_with_retry(f"{JOB_URL}/{job_id}", args.request_timeout, headers=headers)
        data = response.json()["data"]
        state = data["state"]
        if state != last_state:
            print(f"Job state: {state}")
            last_state = state
        if state == "pending":
            pass
        elif state == "running":
            progress = data.get("extractProgress") or {}
            total = progress.get("totalPages")
            extracted = progress.get("extractedPages")
            if total is not None and extracted is not None:
                print(f"Running, total pages: {total}, extracted pages: {extracted}")
            else:
                print("Running...")
        elif state == "done":
            progress = data.get("extractProgress") or {}
            print(
                "Job completed, successfully extracted pages: "
                f"{progress.get('extractedPages')}, start time: {progress.get('startTime')}, end time: {progress.get('endTime')}"
            )
            return data
        elif state == "failed":
            raise RuntimeError(f"Job failed: {data.get('errorMsg')}")
        else:
            print(f"Unknown job state: {state}")
        time.sleep(args.poll_interval)


def download_text(url: str, timeout: float) -> str:
    response = get_with_retry(url, timeout)
    response.encoding = "utf-8"
    return response.text


def download_binary(url: str, path: Path, timeout: float) -> None:
    response = get_with_retry(url, timeout)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)


def image_target(images_dir: Path, name: str) -> Path:
    """Image names come from the API response, so keep them inside images_dir."""
    target = (images_dir / name).resolve()
    if not target.is_relative_to(images_dir.resolve()):
        raise ValueError("image path is outside the output directory")
    return target


def download_images(jobs: list[tuple[str, str]], images_dir: Path, timeout: float) -> tuple[int, list[dict]]:
    """Download what we can; one bad image must not discard text that is already saved."""
    failed = []
    for name, url in jobs:
        try:
            target = image_target(images_dir, name)
            download_binary(url, target, timeout)
            print(f"Image saved to: {target}")
        except (requests.RequestException, OSError, ValueError) as exc:
            print(f"WARNING: image {name} not downloaded: {exc}", file=sys.stderr)
            failed.append({"name": name, "error": str(exc)})
    return len(jobs) - len(failed), failed


def write_outputs(job_data: dict, output_dir: Path, args: argparse.Namespace) -> dict:
    result_url = job_data.get("resultUrl") or {}
    jsonl_url = result_url.get("jsonUrl")
    if not jsonl_url:
        raise RuntimeError(f"Missing resultUrl.jsonUrl in job data: {json.dumps(job_data, ensure_ascii=False)[:1000]}")

    output_dir.mkdir(parents=True, exist_ok=True)
    pages_dir = output_dir / "pages"
    images_dir = output_dir / "images"
    pages_dir.mkdir(parents=True, exist_ok=True)

    jsonl_text = download_text(jsonl_url, args.request_timeout)
    (output_dir / "result.jsonl").write_text(jsonl_text, encoding="utf-8")

    merged_parts: list[str] = []
    page_num = 0
    image_jobs: list[tuple[str, str]] = []
    page_files: list[str] = []

    for line_num, line in enumerate(jsonl_text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        result = item.get("result") or {}
        # Document parsers return layoutParsingResults; PP-OCR models return ocrResults.
        for res in result.get("layoutParsingResults") or result.get("ocrResults") or []:
            markdown = res.get("markdown") or {}
            output_images = dict(res.get("outputImages") or {})
            if "markdown" in res:
                text = markdown.get("text") or ""
            else:
                text = "\n".join((res.get("prunedResult") or {}).get("rec_texts") or [])
                if res.get("ocrImage"):
                    output_images["ocr"] = res["ocrImage"]
            md_path = pages_dir / f"doc_{page_num}.md"
            md_path.write_text(text, encoding="utf-8")
            page_files.append(str(md_path))
            merged_parts.append(f"\n\n<!-- page {page_num} -->\n\n{text}".strip())
            print(f"Markdown document saved at {md_path}")

            if args.download_images:
                image_jobs += (markdown.get("images") or {}).items()
                image_jobs += [(f"{name}_{page_num}.jpg", url) for name, url in output_images.items()]
            page_num += 1

    if page_num == 0:
        raise RuntimeError(f"No page results found; raw response saved at {output_dir / 'result.jsonl'}")

    merged_path = output_dir / "merged.md"
    merged_path.write_text("\n\n".join(merged_parts).strip() + "\n", encoding="utf-8")
    image_count, failed_images = download_images(image_jobs, images_dir, args.request_timeout)
    manifest = {
        "jobId": job_data.get("jobId"),
        "state": job_data.get("state"),
        "jsonlUrl": jsonl_url,
        "outputDir": str(output_dir),
        "mergedMarkdown": str(merged_path),
        "pageMarkdownFiles": page_files,
        "pageCount": page_num,
        "imageCount": image_count,
        "failedImages": failed_images,
        "extractProgress": job_data.get("extractProgress"),
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    args = parse_args()
    if not args.token:
        print("Missing token. Pass --token or set PADDLEOCR_AISTUDIO_TOKEN.", file=sys.stderr)
        return 2

    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_dir = Path(args.output_dir) if args.output_dir else Path.cwd() / "paddleocr-output" / f"{safe_name(args.file_path)}-{timestamp}"
    headers = {"Authorization": f"bearer {args.token}"}

    try:
        optional_payload = build_optional_payload(args)
        job_id = submit_job(args, headers, optional_payload)
        job_data = poll_job(job_id, headers, args)
        manifest = write_outputs(job_data, output_dir, args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print("Done.")
    print(f"Output dir: {manifest['outputDir']}")
    print(f"Merged Markdown: {manifest['mergedMarkdown']}")
    print(f"Pages: {manifest['pageCount']}, images: {manifest['imageCount']}")
    if manifest["failedImages"]:
        print(f"WARNING: {len(manifest['failedImages'])} image(s) not downloaded, see manifest.json", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
