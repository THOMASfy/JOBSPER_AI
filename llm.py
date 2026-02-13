import os
import json
from dotenv import load_dotenv
from openai import OpenAI

# Load the variables from the .env file
load_dotenv("api.env")

def analyze_resume(resume_text, job_desc):
    api_key = os.getenv("PERPLEXITY_API")
    if not api_key:
        raise ValueError("API Key not found! Ensure PERPLEXITY_API is set in your api.env file.")

    # Create client with timeout settings
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.perplexity.ai",
        timeout=300.0  # 5 minutes timeout for API calls
    )

    # Use a default message if job_desc is empty
    jd_content = job_desc if job_desc.strip() else "No specific job description provided. Provide a general professional critique."

    # Limit resume text length to avoid timeout (keep it under 8000 characters)
    if len(resume_text) > 8000:
        resume_text = resume_text[:8000] + "... (truncated)"

    # Optimized prompt - shorter and more direct
    prompt = f"""Analyze this resume against the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_content}

Provide analysis with these BOLD headers:
**KEYWORD GAP ANALYSIS**
(List missing keywords)

**EXPERIENCE & SKILL GAPS**
(List missing experience/certifications)

**ACTIONABLE RECOMMENDATIONS**
(3-4 specific improvements)

Keep response concise with bullet points."""
    
    try:
        response = client.chat.completions.create(
            model="sonar-pro",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a professional ATS resume optimizer. Use Markdown for formatting. Bold all section headers."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=4096,
            stream=False,
            timeout=300.0  # 5 minutes timeout
        )
        return response.choices[0].message.content
    except Exception as e:
        error_msg = str(e)
        if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            raise Exception("API request timeout. Please check your network connection and try again later. If the problem persists, the API service may be responding slowly.")
        else:
            raise Exception(f"API request failed: {error_msg}")

def chat_with_ai(message, conversation_history=None, resume_data=None, resume_text=None):
    """AI chat function with conversation history and resume context"""
    api_key = os.getenv("PERPLEXITY_API")
    if not api_key:
        raise ValueError("API Key not found! Ensure PERPLEXITY_API is set in your api.env file.")

    # Create client with timeout settings
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.perplexity.ai",
        timeout=300.0  # 5 minutes timeout for API calls
    )

    # Build system message with resume context if available
    system_content = "You are a helpful AI assistant. You can help with various questions including career advice, resume tips, job search strategies, and general knowledge. Respond in a friendly and professional manner. Use Markdown for formatting when appropriate."
    
    if resume_data or resume_text:
        system_content += "\n\nIMPORTANT: The user has uploaded a resume. When answering questions about their resume, you have access to the following resume information:"
        if resume_data:
            system_content += f"\n\nRESUME DATA (Structured):\n{json.dumps(resume_data, indent=2, ensure_ascii=False)}"
        if resume_text:
            # Limit resume text length to avoid token limits
            resume_text_limited = resume_text[:5000] if len(resume_text) > 5000 else resume_text
            system_content += f"\n\nRESUME TEXT (Raw):\n{resume_text_limited}"
        system_content += "\n\nWhen the user asks questions about their resume (e.g., 'What is my address?', 'What is my postal code?', 'What skills do I have?', etc.), please answer based on the information provided above. If the information is not available in the resume, politely let them know."

    # Build message history
    messages = [
        {
            "role": "system",
            "content": system_content
        }
    ]
    
    # Add conversation history if exists
    if conversation_history:
        messages.extend(conversation_history)
    
    # Add current user message
    messages.append({"role": "user", "content": message})
    
    try:
        response = client.chat.completions.create(
            model="sonar-pro",
            messages=messages,
            max_tokens=4096,
            stream=False,
            timeout=300.0
        )
        return response.choices[0].message.content
    except Exception as e:
        error_msg = str(e)
        if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            raise Exception("API request timeout. Please check your network connection and try again later.")
        else:
            raise Exception(f"API request failed: {error_msg}")

def generate_interview_question(language, difficulty='medium'):
    """Generate LeetCode-style interview question for a specific programming language"""
    api_key = os.getenv("PERPLEXITY_API")
    if not api_key:
        raise ValueError("API Key not found! Ensure PERPLEXITY_API is set in your api.env file.")

    # Create client with timeout settings
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.perplexity.ai",
        timeout=300.0
    )

    # Build prompt for generating interview question
    prompt = f"""Generate a LeetCode-style algorithm interview question suitable for {language} programming language.
    
Difficulty Level: {difficulty}

Requirements:
1. The question should be similar to real LeetCode problems
2. Include a clear problem description
3. Provide example inputs and expected outputs
4. Include constraints/requirements
5. The problem should be solvable using {language}
6. Format the response in Markdown with clear sections

Please format the response as follows:

**Problem**
[Problem description]

**Examples**
Input: [example input]
Output: [example output]
Explanation: [brief explanation]

**Constraints**
[List constraints]

**Hints**
[Optional hints for solving]

Generate a {difficulty} level problem that tests algorithmic thinking and {language} programming skills."""

    try:
        response = client.chat.completions.create(
            model="sonar-pro",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert technical interviewer specializing in algorithm and data structure questions. Generate realistic LeetCode-style problems. Respond in English."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=2048,
            stream=False,
            timeout=300.0
        )
        return response.choices[0].message.content
    except Exception as e:
        error_msg = str(e)
        if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            raise Exception("API request timeout. Please check your network connection and try again.")
        else:
            raise Exception(f"API request failed: {error_msg}")
