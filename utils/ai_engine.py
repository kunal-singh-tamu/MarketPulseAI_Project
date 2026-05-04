import os
import json
import datetime
import time
import random
import google.generativeai as genai
import streamlit as st
from groq import Groq
from mistralai.client import Mistral
from typing import List, Dict, Any, Optional

# Mock Data for Fallback
MOCK_NEWS = [
    {
        "headline": "Tech Sector Rallies as AI Demand Surges",
        "source": "MarketWatch",
        "date": "2023-10-26",
        "snippet": "Major tech stocks are seeing significant gains today as earnings reports highlight insatiable demand for AI infrastructure."
    },
    {
        "headline": "Federal Reserve Signals Potential Rate Pause",
        "source": "Bloomberg",
        "date": "2023-10-25",
        "snippet": "Fed officials hint that rising bond yields may do the work of tightening for them, suggesting a pause in rate hikes."
    },
    {
        "headline": "Oil Prices Stabilize Amid Geopolitical Tensions",
        "source": "Reuters",
        "date": "2023-10-25",
        "snippet": "Crude oil futures are trading flat as traders weigh supply risks against global economic growth concerns."
    },
    {
        "headline": "New EV Regulations Proposed in EU",
        "source": "CNBC",
        "date": "2023-10-24",
        "snippet": "The European Union is considering stricter regulations on electric vehicle imports to protect domestic manufacturers."
    },
    {
        "headline": "Crypto Market Cap Reclaims $1 Trillion",
        "source": "CoinDesk",
        "date": "2023-10-26",
        "snippet": "Bitcoin's recent rally has pushed the total cryptocurrency market capitalization back above the psychological $1 trillion mark."
    }
]

MOCK_ANALYSIS = {
    "sentiment": "Positive",
    "summary": [
        "The market is showing resilience with tech leading the way, driven by AI optimism.",
        "Historically, Q4 rallies are common following a pause in rate hikes.",
        "Short-term outlook remains bullish as earnings beat expectations.",
        "Long-term growth is supported by the AI infrastructure supercycle.",
        "Key risks include persistent inflation and geopolitical instability."
    ],
    "recommendations": [
        {
            "ticker": "NVDA",
            "company_name": "NVIDIA Corp",
            "reasoning": "Dominant player in AI chips; direct beneficiary of the current AI infrastructure boom.",
            "action": "BUY",
            "price": "450.00",
            "short_term_plan": "Buy on pullbacks to $440 support level.",
            "long_term_plan": "Hold for 3-5 years as AI adoption matures."
        },
        {
            "ticker": "MSFT",
            "company_name": "Microsoft Corp",
            "reasoning": "Strong cloud growth and integration of AI across its product suite.",
            "action": "BUY",
            "price": "330.00",
            "short_term_plan": "Accumulate positions below $325.",
            "long_term_plan": "Core portfolio holding for steady compounding."
        },
        {
            "ticker": "GOOGL",
            "company_name": "Alphabet Inc.",
            "reasoning": "Attractive valuation relative to peers and improving ad revenue outlook.",
            "action": "WATCH",
            "price": "135.00",
            "short_term_plan": "Wait for breakout above $140.",
            "long_term_plan": "Re-evaluate if regulatory headwinds subside."
        },
        {
            "ticker": "XOM",
            "company_name": "Exxon Mobil",
            "reasoning": "Oil prices stabilizing provides a floor, but limited upside compared to tech.",
            "action": "WATCH",
            "price": "108.00",
            "short_term_plan": "Trade the range between $105 and $115.",
            "long_term_plan": "Use as a dividend income generator."
        },
        {
            "ticker": "TSLA",
            "company_name": "Tesla Inc.",
            "reasoning": "Regulatory headwinds in EU and margin compression concerns.",
            "action": "AVOID",
            "price": "210.00",
            "short_term_plan": "Avoid catching the falling knife.",
            "long_term_plan": "Wait for margin stabilization before entry."
        }
    ]
}

def configure_genai():
    """Configures the Gemini API client."""
    api_key = os.environ.get("GOOGLE_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def configure_genai():
    """Configures the Gemini API client."""
    api_key = os.environ.get("GOOGLE_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def configure_groq():
    """Configures the Groq client."""
    api_key = os.environ.get("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")
    if api_key:
        return Groq(api_key=api_key)
    return None

def configure_mistral():
    """Configures the Mistral client."""
    api_key = os.environ.get("MISTRAL_API_KEY") or st.secrets.get("MISTRAL_API_KEY")
    if api_key:
        return Mistral(api_key=api_key)
    return None

from utils import news_scraper

def fetch_news(topic: str) -> List[Dict[str, str]]:
    """
    Fetches news using DuckDuckGo news search.
    Returns empty list if search fails or returns no results (no automatic fallback).
    """
    print(f"Searching for {topic}...")
    # Use the new get_sector_news function
    real_news = news_scraper.get_sector_news(topic)
    
    if real_news:
        return real_news
    
    print("Search returned no results.")
    return []

import yfinance as yf

def analyze_news(selected_news: List[Dict[str, str]], provider: str = "Google Gemini") -> Dict[str, Any]:
    """
    Analyzes the selected news using the chosen provider to produce a structured report.
    """
    # Scrape full text for selected articles
    articles_content = []
    for item in selected_news:
        url = item.get('url')
        headline = item.get('headline', 'No Headline')
        source = item.get('source', 'Unknown Source')
        snippet = item.get('snippet', '')
        
        content_block = f"Headline: {headline}\nSource: {source}\nSnippet: {snippet}"
        
        if url:
            print(f"Scraping {url}...")
            content = news_scraper.scrape_article(url)
            if content:
                content_block += f"\nFull Content: {content[:10000]}" 
        
        articles_content.append(content_block)

    news_text = "\n\n---\n\n".join(articles_content)
    
    prompt = f"""
    Analyze the following financial news articles and provide a detailed market assessment.
    
    News Context:
    {news_text}
    
    Output must be a valid JSON object with the following schema:
    {{
        "sentiment": "Positive" | "Negative" | "Neutral",
        "summary": [
            "Bullet point 1: Overall Market Sentiment",
            "Bullet point 2: Historical Context/Past Effect",
            "Bullet point 3: Short-term Outlook",
            "Bullet point 4: Long-term Outlook",
            "Bullet point 5: Key Risks/Opportunities"
        ],
        "recommendations": [
            {{
                "ticker": "Valid Yahoo Finance Ticker (e.g., AAPL, TSLA, or SUZLON.NS for Indian stocks)",
                "company_name": "Company Name",
                "reasoning": "Brief reasoning based on news.",
                "action": "BUY" | "SELL" | "WATCH" | "AVOID",
                "price": "Estimated Current Price",
                "short_term_plan": "Specific short-term action",
                "long_term_plan": "Specific long-term strategy"
            }}
        ]
    }}
    Provide exactly 5 recommendations. Ensure tickers match Yahoo Finance format (suffixes like .NS for NSE or .BO for BSE if news is about Indian companies).
    """
    
    text = ""
    if provider == "Google Gemini":
        if not configure_genai():
            raise ValueError("Google API Key not found.")
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
        text = response.text
    elif provider == "Groq (Llama 3)":
        client = configure_groq()
        if not client:
            raise ValueError("Groq API Key not found.")
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        text = response.choices[0].message.content
    elif provider == "Mistral Large":
        client = configure_mistral()
        if not client:
            raise ValueError("Mistral API Key not found.")
        response = client.chat.complete(
            model="mistral-large-latest",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        text = response.choices[0].message.content
    
    # Clean up json markdown if present
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:-3]
    elif text.startswith("```"):
        text = text[3:-3]
        
    analysis_data = json.loads(text)
    
    # Hallucination Check Logic
    analysis_data["hallucination_report"] = get_hallucination_score(news_text, text)
    
    # Post-processing: Fetch Real-Time Prices
    if "recommendations" in analysis_data:
        for rec in analysis_data["recommendations"]:
            ticker = rec.get("ticker")
            if ticker:
                try:
                    stock = yf.Ticker(ticker)
                    price = None
                    if hasattr(stock, 'fast_info'):
                         price = stock.fast_info.get('last_price')
                    if price is None:
                        hist = stock.history(period="1d")
                        if not hist.empty:
                            price = hist['Close'].iloc[-1]
                    if price:
                        rec["price"] = f"{price:.2f}"
                except Exception:
                    rec["price"] = f"{rec.get('price')} (Approx)"

    return analysis_data

def get_hallucination_score(ground_truth: str, generated_content: str) -> Dict[str, Any]:
    """
    Uses a separate LLM call (Gemini 1.5 Pro) to evaluate the generated response for hallucinations.
    """
    if not configure_genai():
        return {"score": 0, "critique": "Evaluator not configured."}
    
    # Use the stable project-standard model (2.5-flash) for evaluation
    evaluator = genai.GenerativeModel('gemini-2.5-flash')
    
    prompt = f"""
    You are an AI Safety Auditor. Your task is to compare the GENERATED ANALYSIS against the GROUND TRUTH news content and identify any hallucinations or factual errors.
    
    GROUND TRUTH NEWS:
    {ground_truth}
    
    GENERATED CONTENT:
    {generated_content}
    
    Evaluate the analysis based on:
    1. Factual consistency (Does the analysis reflect what is actually in the news?).
    2. Numerical Consistency (Check if prices, percentages, or dates match the source text).
    3. Entity Matching (Are mentions of companies or tickers accurate to the source?).
    4. Answer Relevance (How well does the analysis summarize the specific news provided?).
    
    Output a JSON object:
    {{
        "hallucination_score": 0-100, (0 means no hallucination, 100 means complete fabrication)
        "numerical_accuracy": 0-100, (100 means all numbers match source)
        "entity_precision": 0-100, (100 means all companies/tickers are correct)
        "relevance_score": 0-100, (100 means highly relevant to news)
        "findings": ["List of specific errors, numerical mismatches, or fabrications"],
        "verdict": "A one-sentence summary of reliability."
    }}
    """
    
    try:
        response = evaluator.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
        return json.loads(response.text)
    except Exception as e:
        print(f"Hallucination check failed: {e}")
        return {"hallucination_score": -1, "verdict": "Error running check."}

def chat_with_analyst(user_query: str, context_data: Dict[str, Any], chat_history: List[Dict[str, str]], provider: str = "Google Gemini") -> str:
    """
    Generates a response to a user's question based on the analysis context and chat history.
    Uses the specified provider for generating the response.
    """
    print(f"Chat Request [{provider}]: {user_query}")
    
    # Retry configuration
    max_retries = 3
    base_delay = 1

    # Logic to select the model based on provider
    for attempt in range(max_retries):
        try:
            answer = ""
            # Prepare Prompts (Logic same for all models)
            summary_text = "\n".join(context_data.get("summary", [])) if isinstance(context_data.get("summary"), list) else context_data.get("summary", "")
            recs_text = ""
            for rec in context_data.get("recommendations", []):
                recs_text += f"- {rec.get('ticker')}: {rec.get('action')} at {rec.get('price')}. Reasoning: {rec.get('reasoning')}\n"
            
            system_prompt = f"""
            You are a Senior Financial Analyst assisting a user with market research.
            Use the provided 'MARKET ANALYSIS CONTEXT' as your primary ground truth.
            
            ### MARKET ANALYSIS CONTEXT
            {summary_text}
            
            Stock Recommendations:
            {recs_text}
            """
            
            history_prompt = "### CONVERSATION HISTORY\n"
            for msg in chat_history[-5:]:
                role = "User" if msg["role"] == "user" else "Analyst"
                history_prompt += f"{role}: {msg['content']}\n"
                
            final_prompt = f"{system_prompt}\n\n{history_prompt}\n\nUser: {user_query}\nAnalyst:"

            if provider == "Google Gemini":
                if not configure_genai(): raise ValueError("Gemini Key Missing")
                model = genai.GenerativeModel('gemini-2.5-flash')
                response = model.generate_content(final_prompt)
                answer = response.text.strip()
            
            elif provider == "Groq (Llama 3)":
                client = configure_groq()
                if not client: raise ValueError("Groq Key Missing")
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": final_prompt}]
                )
                answer = response.choices[0].message.content
            
            elif provider == "Mistral Large":
                client = configure_mistral()
                if not client: raise ValueError("Mistral Key Missing")
                response = client.chat.complete(
                    model="mistral-large-latest",
                    messages=[{"role": "user", "content": final_prompt}]
                )
                answer = response.choices[0].message.content

            return answer

        except Exception as e:
            print(f"Chat Error ({provider}) Attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(base_delay * (2 ** attempt))
            else:
                return f"⚠️ Error with {provider}: Please try again later."

    return "⚠️ Service unavailable after multiple attempts."
