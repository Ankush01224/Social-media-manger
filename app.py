import streamlit as st
import asyncio
import json
# Importing the logic built in the previous video steps
from social_media import generate_content, get_transcript 

# ==========================================
# 1. Page Configuration & Setup
# ==========================================
st.set_page_config(
    page_title="Social Media Content Generator",
    page_icon="📱",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Optional: Custom CSS to make the UI look polished like a real app
st.markdown("""
    <style>
    .main {
        padding: 1rem 2rem;
    }
    .stButton>button {
        width: 100%;
        font-weight: bold;
    }
    .footer {
        text-align: center;
        margin-top: 50px;
        color: #888888;
        font-size: 14px;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. Header Section
# ==========================================
st.title("📱 Social Media Content Generator")
st.markdown("""
This app generates social media content based on a YouTube video transcript. 
Enter your YouTube video ID and your query to instantly generate tailored content 
for platforms like LinkedIn, Instagram, and Twitter.
""")
st.divider()

# ==========================================
# 3. Input Section
# ==========================================
st.subheader("1. Video Details")

# Input field for Video ID
video_id = st.text_input(
    "Enter YouTube Video ID", 
    placeholder="e.g., DfFoMhfYNLI",
    help="You can find the 11-character ID at the end of the YouTube URL (v=YOUR_ID)"
)

# Input field for the Query/Prompt
query = st.text_area(
    "Your Query / Instructions", 
    placeholder="e.g., Generate a professional LinkedIn post and a catchy Instagram caption highlighting the key takeaways from this video.",
    height=100
)

st.divider()

# ==========================================
# 4. Platform Selection Section
# ==========================================
st.subheader("2. Select Platforms")
st.write("Choose the social media platforms you want to generate content for:")

# Creating columns for checkboxes to keep the UI clean
col1, col2, col3 = st.columns(3)
with col1:
    linkedin = st.checkbox("LinkedIn", value=True)
with col2:
    instagram = st.checkbox("Instagram")
with col3:
    twitter = st.checkbox("Twitter")

st.divider()

# ==========================================
# 5. Action and Processing Section
# ==========================================
# Button to trigger content creation
generate_button = st.button("Generate Content", type="primary", disabled=not video_id)

if generate_button:
    # Compile the list of selected platforms
    platforms = []
    if linkedin: platforms.append("LinkedIn")
    if instagram: platforms.append("Instagram")
    if twitter: platforms.append("Twitter")
    
    # Input Validation
    if not platforms:
        st.warning("⚠️ Please select at least one social media platform.")
    elif not query:
        st.warning("⚠️ Please enter a query or instruction for the AI.")
    else:
        # Processing phase with visual feedback
        with st.spinner("⏳ Fetching transcript and generating content... This may take a few minutes."):
            try:
                # Step A: Fetch the YouTube Transcript
                transcript = get_transcript(video_id)
                
                if transcript:
                    st.success("✅ Transcript fetched successfully! Generating your posts...")
                    
                    # Step B: Generate content for each selected platform
                    results_container = st.container()
                    
                    with results_container:
                        for platform in platforms:
                            st.markdown(f"### 📝 {platform} Post")
                            
                            # Create a placeholder for the output
                            output_placeholder = st.empty()
                            
                            # Asynchronously call the AI agent
                            try:
                                result = asyncio.run(generate_content(transcript, platform, query))
                                output_placeholder.info(result)
                            except Exception as agent_error:
                                output_placeholder.error(f"Failed to generate {platform} content: {agent_error}")
                            
                            st.markdown("---")
                            
                else:
                    st.error("❌ Failed to fetch transcript. Please ensure the video ID is correct and the video has closed captions enabled.")
                    
            except Exception as e:
                # Top-level error handling for API crashes or network failures
                st.error(f"🚨 An unexpected error occurred: {str(e)}")
                st.info("Tip: Ensure your API keys are correctly set in your .env file and that you have sufficient token limits.")

# ==========================================
# 6. Footer Section
# ==========================================
st.markdown("""
    <div class="footer">
        <p>Powered by Gemini / OpenAI Models | Built with Streamlit</p>
    </div>
""", unsafe_allow_html=True)