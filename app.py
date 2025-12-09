import streamlit as st
import pandas as pd
import re
import matplotlib.pyplot as plt
import seaborn as sns
import emoji
from collections import Counter

# --- 1. THE PARSER FUNCTION ---
def parse_whatsapp(uploaded_file):
    # Convert the uploaded file (bytes) to text (string)
    data = uploaded_file.getvalue().decode("utf-8")
    
    # Regex Pattern
    pattern = r'(\d{1,2}/\d{1,2}/\d{2,4}), (\d{1,2}:\d{2}\s?[ap]m?) - ([^:]+): (.+)'
    messages = re.findall(pattern, data)
    
    if len(messages) == 0:
        return pd.DataFrame() # Empty if failed

    df = pd.DataFrame(messages, columns=['Date', 'Time', 'User', 'Message'])
    
    # Combine Date/Time for correct sorting
    df['FullTimestamp'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], format='%d/%m/%y %I:%M %p', errors='coerce')
    # Fallback if the format above fails (sometimes it's 4-digit year)
    if df['FullTimestamp'].isnull().all():
        df['FullTimestamp'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], errors='coerce')

    df['Hour'] = df['FullTimestamp'].dt.hour
    return df

# --- 2. THE APP LAYOUT ---
st.title("💬 WhatsApp Chat Analyzer")
st.write("Export your chat to .txt (without media) and drop it here!")

# File Uploader
uploaded_file = st.file_uploader("Upload WhatsApp .txt file", type="txt")

if uploaded_file is not None:
    # Run the parser
    df = parse_whatsapp(uploaded_file)
    
    if df.empty:
        st.error("Could not parse the file. Is it a valid WhatsApp export?")
    else:
        st.success(f"✅ Loaded {len(df)} messages!")

        # --- SECTION A: LEADERBOARD ---
        st.header("🏆 The Chatterbox Leaderboard")
        col1, col2 = st.columns(2)
        
        # Metric
        top_user = df['User'].value_counts().idxmax()
        col1.metric("Most Active User", top_user)
        col2.metric("Total Messages", len(df))
        
        # Chart
        author_counts = df['User'].value_counts().head(10)
        st.bar_chart(author_counts)

        # --- SECTION B: ACTIVITY TIME ---
        st.header("🌙 When are we active?")
        hourly_counts = df['Hour'].value_counts().sort_index()
        st.line_chart(hourly_counts)

        # --- SECTION C: EMOJI ANALYSIS ---
        st.header("😂 Top Emojis")
        
        # Helper to extract emojis
        def get_emojis(text):
            return [char for char in text if char in emoji.EMOJI_DATA]

        all_emojis_list = []
        for message in df['Message']:
            all_emojis_list.extend(get_emojis(str(message)))
            
        if all_emojis_list:
            top_emojis = Counter(all_emojis_list).most_common(5)
            # Display nicely
            for em, count in top_emojis:
                st.write(f"**{em}** appeared {count} times")
        else:
            st.write("No emojis found in this chat!")
