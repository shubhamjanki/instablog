import os
import yt_dlp
from typing import Dict, Any

# assuming google-genai import path
from google import generativeai as genai

from .config import settings


def download_audio(url: str, output_path: str) -> str:
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
    return info.get("title", "audio")


def extract_metadata(url: str) -> Dict[str, Any]:
    # placeholder: could parse youtube info
    return {"source_url": url}


def transcribe_audio(file_path: str) -> str:
    # stub for transcription service
    # in production call genai audio transcription
    return "Transcribed text from audio"


def generate_blog_post(transcript: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    prompt = f"Write a blog post based on the following transcript:\n{transcript}"
    response = genai.Text.create(
        model="gemini-1",
        prompt=prompt,
        max_output_tokens=500,
    )
    text = response.text if hasattr(response, "text") else response["output_text"]
    return {"title": "Generated Title", "content": text, "tags": [], "category": None}


def process_url(url: str) -> Dict[str, Any]:
    # This combines all steps for convenience
    temp_audio = "temp_audio.%(ext)s"
    download_audio(url, temp_audio)
    metadata = extract_metadata(url)
    transcript = transcribe_audio(temp_audio)
    blog = generate_blog_post(transcript, metadata)
    blog["url"] = url
    return blog
