import asyncio
import os
from youtube_transcript_api import YouTubeTranscriptApi
from agents import Agent, Runner, ItemHelpers, set_default_openai_client, set_default_openai_api, function_tool
from openai import AsyncOpenAI, OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

# Set up the OpenAI client for agents to use Gemini
gemini_async_client = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url=GEMINI_BASE_URL,
)
set_default_openai_client(gemini_async_client)
set_default_openai_api("chat_completions")

# Client for standard tool calls
gemini_client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url=GEMINI_BASE_URL,
)

@function_tool
def generate_content_tool(video_transcript: str, social_media_platform: str) -> str:
    """
    Generates a social media post based on the video transcript and specified platform.
    """
    print(f"Generating social media content for {social_media_platform}...")

    response = gemini_client.chat.completions.create(
        model="gemini-2.0-flash",
        messages=[
            {
                "role": "user",
                "content": (
                    f"Here is a new video transcript:\n\n"
                    f"{video_transcript}\n\n"
                    f"Generate a social media post for {social_media_platform}."
                ),
            }
        ],
        max_tokens=2500,
    )

    return response.choices[0].message.content

# Content Writer Agent definition
content_writer_agent = Agent(
    name="content writer agent",
    instructions="""You are a talented content writer. You write engaging, humorous, informative, and highly readable social media posts.
      You will be given a video transcript and social media platform.
      You have to generate social media posts based on the video transcript and also the social media platforms as well.
      You may search the web for the up-to-date information on the topic and fill in some useful details if needed.""",
    model="gemini-2.0-flash",
    tools=[generate_content_tool],
)

def get_transcript(video_id: str, languages: list = None) -> str:
    """
    Retrieves the transcript for a YouTube video, with automatic language fallback.
    """
    if languages is None:
        languages = ["en"]
        
    ytt_api = YouTubeTranscriptApi()
    
    try:
        fetched_transcript = ytt_api.fetch(video_id, languages=languages)
        return " ".join(snippet.text for snippet in fetched_transcript.snippets)
    except Exception as e:
        from youtube_transcript_api._errors import (
            CouldNotRetrieveTranscript,
            VideoUnavailable,
            InvalidVideoId,
            NoTranscriptFound,
            TranscriptsDisabled
        )
        
        if isinstance(e, NoTranscriptFound):
            try:
                # Fallback: List transcripts and fetch the first one available in any language
                transcript_list = ytt_api.list(video_id)
                first_transcript = next(iter(transcript_list))
                fetched_transcript = first_transcript.fetch()
                return " ".join(snippet.text for snippet in fetched_transcript.snippets)
            except Exception:
                raise Exception(f"No transcripts found in any language for video {video_id}.")
                
        elif isinstance(e, VideoUnavailable):
            raise Exception(f"Video {video_id} is private, deleted, or unavailable in your region.")
            
        elif isinstance(e, TranscriptsDisabled):
            raise Exception(f"Transcripts/captions are disabled for video {video_id}.")
            
        elif isinstance(e, InvalidVideoId):
            raise Exception(f"Invalid video ID: {video_id}.")
            
        else:
            raise Exception(f"Could not retrieve transcript for video {video_id}: {str(e)}")

async def generate_content(video_transcript: str, social_media_platform: str, query: str) -> str:
    """
    Called by app.py to generate content using the agent.
    """
    prompt = (
        f"Generate a {social_media_platform} post from this transcript: {video_transcript[:10000]}...\n\n"
        f"Instructions: {query}"
    )
    input_items = [{"content": prompt, "role": "user"}]
    
    result = await Runner.run(content_writer_agent, input_items)
    output = ItemHelpers.txt_message_outputs(result.new_items)
    return output

async def main():
    video_id = "OZ5OZZZ2cvk"
    try:
        transcript = get_transcript(video_id)
        print("Transcript fetched successfully!")
        
        output = await generate_content(
            transcript, 
            "LinkedIn", 
            "Generate a professional LinkedIn post highlighting key takeaways."
        )
        print("\nGenerated post:\n", output)
    except Exception as e:
        print(f"Execution failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
