# reel_to_blog_demo.py
# A Streamlit demo: Instagram Reel → MP3 → Transcription → Blog Post (using Gemini API)

import os
import tempfile
import json
import re
import streamlit as st
import yt_dlp
import google.generativeai as genai
from dotenv import load_dotenv  # optional, for local .env support

# ------------------------------
#  Page setup
# ------------------------------
st.set_page_config(page_title="Reel to Blog Demo", layout="centered")
st.title("🎬 Instagram Reel → Blog Post (Gemini Demo)")
st.markdown(
    "⚠️ **Disclaimer:** This demo downloads Instagram content for educational purposes. "
    "It may violate Instagram's Terms of Service. Use responsibly and prefer the official API for production."
)

# ------------------------------
#  API Key input (from .env or sidebar)
# ------------------------------
load_dotenv()  # load variables from .env if present
api_key = "AIzaSyAcz5l69vlpnmXEOLUov96UhVw5Qdiq72U"
if not api_key:
    api_key = st.sidebar.text_input("Enter your Gemini API Key", type="password")
    if not api_key:
        st.info("Please enter your Gemini API key to proceed.", icon="🔑")
        st.stop()

genai.configure(api_key=api_key)

# ------------------------------
#  Helper functions
# ------------------------------
def download_audio(url):
    """
    Download the best audio from an Instagram reel and convert to MP3.
    Returns path to the MP3 file.
    """
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmpfile:
        output_template = tmpfile.name.replace(".mp3", "")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_template,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        # yt-dlp creates {output_template}.mp3
        return output_template + ".mp3"
    except Exception as e:
        st.error(f"Download failed: {e}")
        return None

def extract_metadata(url):
    """
    Extract metadata from Instagram post/reel (creator, description, date, etc.)
    """
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        
        metadata = {
            'creator': info.get('uploader', 'Unknown'),
            'description': info.get('description', 'No description available'),
            'upload_date': info.get('upload_date', 'Unknown'),
            'likes': info.get('like_count', 'N/A'),
            'views': info.get('view_count', 'N/A'),
            'comments': info.get('comment_count', 'N/A'),
            'duration': info.get('duration', 'N/A'),
            'title': info.get('title', 'No title'),
        }
        return metadata
    except Exception as e:
        st.error(f"Metadata extraction failed: {e}")
        return None

def transcribe_audio(audio_path):
    """
    Upload audio file to Gemini and request transcription.
    """
    try:
        # Upload the file (remains active for ~48 hours)
        file = genai.upload_file(audio_path)
        st.success(f"Uploaded {file.display_name}")

        # Use Gemini 2.5 Flash for transcription
        model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        prompt = "Generate a transcript of the speech."
        response = model.generate_content([prompt, file])
        return response.text
    except Exception as e:
        st.error(f"Transcription failed: {e}")
        return None


def generate_blog_post(transcript):
    """
    Use Gemini to generate a blog post (title, content, tags, category) from the transcript.
    Uses temperature=0 and system instructions for consistent, deterministic output.
    Includes validation and retry logic.
    """
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction="You are an AI assistant that converts video transcripts into engaging blog posts. Always return ONLY valid JSON with no additional text, markdown, or code blocks. Be consistent in your formatting."
    )
    
    prompt = f"""Convert this transcript into a blog post. Return ONLY valid JSON (no markdown, no code blocks).

HERE IS A SAMPLE POST TO MIMIC:
Title: Beyond Basic Prompts: The Advanced Workflow for Stunning Websites
Category: Technology
Tags: ["Web Design", "UI/UX", "Web Development", "Design Workflow", "Google Stitch"]

Body:
\"\"\"Are you struggling to create truly exceptional websites using just basic AI prompts for your UI? If your designs often feel generic or fall short of professional standards, it's time to elevate your approach. Building high-quality, unique websites demands more than simple prompting; it requires a structured and advanced workflow. Let's dive into how you can achieve this.

Forget the limitations of basic AI UI generation. To craft visually appealing and highly functional websites, you need a strategic pathway. Here is the workflow that will transform your website development process:

1. Inspiration from Dribbble: Start your design journey by heading over to Dribbble. This platform is an incredible resource for design ideas and trends. Browse through various projects, gather inspiration, and understand current UI/UX best practices. This initial step is crucial for conceptualizing a unique and engaging user interface.

2. Design with Google Stitch: Once you have a clear vision, it's time to bring your app idea to life using Google Stitch (specifically, its MCP server). Stitch provides a powerful environment to translate your concepts into concrete design elements, helping you sculpt your UI with precision.

3. Integrate with Anti-Gravity or Cloud Code: To move from design to a functional product, you'll need to connect your Stitch designs with robust backend services. Integrate with Anti-Gravity or Cloud Code to ensure your designs are ready for implementation. This integration is key to building dynamic and interactive web applications.\"\"\"

4. Generate the Code: Finally, with your meticulously crafted design in place and connected to the necessary backend services, you can then proceed to generate the actual code for your design. This step effectively bridges the gap between your visual concept and a working website, allowing for efficient development.

This comprehensive workflow is designed to help you move beyond basic UI generation and empower you to build websites that truly stand out. The complete, detailed article outlining this entire process is available for those ready to take their web design skills to the next level. Comment below, and we'll send you the link to unlock your potential in professional web design!

REQUIRED JSON FORMAT (example):
{{
  "title": "Catchy Blog Title Here",
  "content": "<p>First paragraph with main ideas.</p><p>Second paragraph with more details.</p>",
  "tags": ["tag1", "tag2", "tag3"],
  "category": "Technology"
}}

RULES:
- Use ONLY these categories: [Technology, Travel, Food, Lifestyle, Education, Entertainment, DIY, Health]
- Content must use <p> tags for paragraphs, NO other HTML
- **Headings and main points within paragraphs should be wrapped in <strong> tags or bolded**
- Avoid any promotional phrases such as "check in the description" or "click on the link for the blog post".
- Tags: exactly 3-5 tags, lowercase, relevant
- Title: concise and engaging
- Return ONLY the JSON object, nothing else

Transcript:
\"\"\"
{transcript}
\"\"\"

Return valid JSON:"""
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0,  # Deterministic output - no randomness
                    top_p=0.95,
                    top_k=0,
                )
            )
            text = response.text.strip()
            
            # Remove any markdown code blocks
            text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text, flags=re.MULTILINE)
            text = text.strip()
            
            # Validate JSON
            data = json.loads(text)
            
            # Validate required keys
            required_keys = {'title', 'content', 'tags', 'category'}
            if not all(key in data for key in required_keys):
                raise ValueError(f"Missing required keys. Expected: {required_keys}")
            
            # Validate types
            if not isinstance(data['title'], str):
                raise ValueError("title must be string")
            if not isinstance(data['content'], str):
                raise ValueError("content must be string")
            if not isinstance(data['tags'], list):
                raise ValueError("tags must be array")
            if not isinstance(data['category'], str):
                raise ValueError("category must be string")
            
            # Validate category
            valid_categories = ['Technology', 'Travel', 'Food', 'Lifestyle', 'Education', 'Entertainment', 'DIY', 'Health']
            if data['category'] not in valid_categories:
                raise ValueError(f"Invalid category. Must be one of: {valid_categories}")
            
            return data
            
        except json.JSONDecodeError as e:
            if attempt < max_retries - 1:
                st.warning(f"Attempt {attempt + 1}: Invalid JSON format, retrying...")
                continue
            else:
                st.error(f"Failed to parse JSON after {max_retries} attempts. Raw output:\n{text}")
                return None
        except ValueError as e:
            if attempt < max_retries - 1:
                st.warning(f"Attempt {attempt + 1}: {str(e)}, retrying...")
                continue
            else:
                st.error(f"Validation failed: {str(e)}")
                return None
        except Exception as e:
            st.error(f"Error generating blog post: {e}")
            return None


# ------------------------------
#  Main UI
# ------------------------------
url = st.text_input("Instagram Reel URL", placeholder="https://www.instagram.com/reel/...")

if st.button("Process Reel") and url:
    with st.spinner("Extracting metadata..."):
        metadata = extract_metadata(url)
        if not metadata:
            st.stop()

    # Display metadata
    st.subheader("📋 Post Metadata")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Creator:** {metadata['creator']}")
        st.markdown(f"**Upload Date:** {metadata['upload_date']}")
        st.markdown(f"**Duration:** {metadata['duration']}s" if metadata['duration'] != 'N/A' else "**Duration:** N/A")
    with col2:
        st.markdown(f"**Views:** {metadata['views']:,}" if metadata['views'] != 'N/A' else "**Views:** N/A")
        st.markdown(f"**Likes:** {metadata['likes']:,}" if metadata['likes'] != 'N/A' else "**Likes:** N/A")
        st.markdown(f"**Comments:** {metadata['comments']:,}" if metadata['comments'] != 'N/A' else "**Comments:** N/A")
    
    st.markdown(f"**Title:** {metadata['title']}")
    st.markdown(f"**Description:**\n{metadata['description']}")
    st.divider()

    with st.spinner("Downloading audio..."):
        audio_path = download_audio(url)
        if not audio_path:
            st.stop()

    # Show audio player
    st.audio(audio_path, format="audio/mp3")

    with st.spinner("Transcribing with Gemini..."):
        transcript = transcribe_audio(audio_path)
        if not transcript:
            st.stop()

    st.subheader("📝 Raw Transcript")
    st.write(transcript)

    with st.spinner("Generating blog post..."):
        blog_data = generate_blog_post(transcript)

    if blog_data:
        st.subheader("📄 Generated Blog Post")
        st.markdown(f"### {blog_data['title']}")
        st.markdown(blog_data['content'], unsafe_allow_html=True)
        st.markdown(f"**Category:** {blog_data['category']}")
        st.markdown(f"**Tags:** {', '.join(blog_data['tags'])}")

    # Clean up temporary audio file
    os.unlink(audio_path)