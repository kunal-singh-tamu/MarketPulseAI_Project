# Hallucination Management Framework: MarketPulseAI

This document tracks the techniques, methods, and strategies implemented in this project to ensure data integrity and minimize AI fabrications (hallucinations).

## 1. Currently Implemented Techniques

### A. Dual-LLM Auditor Pattern (Active Verification)
*   **Mechanism**: A secondary "Auditor" model (Gemini 2.5 Flash) is invoked immediately after the primary analysis.
*   **Workflow**: The Auditor receives the original scraped news text (Ground Truth) and the generated analysis. It is tasked with being a "Safety Critic."
*   **Metrics Generated**:
    *   **Hallucination Score (0-100)**: Measures the overall level of fabrication.
    *   **Numerical Accuracy**: Checks if prices, percentage changes, and dates in the summary match the article text.
    *   **Entity Precision**: Ensures all company names and stock tickers mentioned actually appeared in the source articles.
    *   **Relevance Score**: Verifies that the analysis is focused on the provided news rather than general training data.

### B. Prompt-Level Constraints
*   **Context Locking**: The Analyst prompt explicitly defines the provided news text as the only valid context for the summary.
*   **Structured Ticker Requirements**: Specific instructions to use valid Yahoo Finance formats (e.g., `.NS` for Indian stocks) to prevent the "Ticker Hallucination" where the AI invents delisted or incorrect symbols.

### C. Multi-Model Persistence & Comparison
*   **Mechanism**: The system allows side-by-side comparison of **Gemini**, **Llama 3**, and **Mistral Large**.
*   **Impact**: Users can cross-reference different "opinions" on the same ground truth. If one model identifies a "BUY" and another a "SELL," it flags a higher risk of subjective interpretation or potential hallucination.

---

## 2. Advanced Methods (Exploration List)

The following techniques were discussed as potential future enhancements to further harden the project against hallucinations:

### A. Canonical Fact Base (Source of Truth)
*   **Method**: A pre-processing step where a model creates a structured "Master Fact File" (JSON) listing every factual claim from the news.
*   **Benefit**: Downstream models are locked to this file, making verification deterministic rather than probabilistic.

### B. Natural Language Inference (NLI)
*   **Method**: Using a specialized, smaller model (like a BERT-based NLI) to check if the summary **entails**, **contradicts**, or is **neutral** relative to the source text.
*   **Benefit**: Provides a rigorous logical check that doesn't rely on a "chatty" LLM for auditing.

### C. Citation-to-Source Mapping
*   **Method**: Forcing the Analyst to include inline citations (e.g., `[Article 1, Para 2]`) for every claim.
*   **Benefit**: Allows the UI to provide hoverable tooltips that highlight the exact sentence in the original article that supports a claim.

### D. Self-Consistency (Majority Voting)
*   **Method**: Running the same analysis three times with a high temperature and checking for consensus.
*   **Benefit**: Statistical approach to find the "common truth" and discard outliers.

### E. Deterministic Numerical Verification
*   **Method**: Using regex or named entity recognition (NER) to extract numbers from both the analysis and the source, then using standard Python logic to compare them.
*   **Benefit**: Zero-room-for-error checking for stock prices and percentages.

---

## 3. Current Checklist for Response Reliability
- [ ] Ticker appears in both news and yfinance API.
- [ ] No numbers (prices/percentages) exist in summary that aren't in source.
- [ ] Final verdict from Auditor is "Reliable".
- [ ] Sentiment matches the tone of the provided bullet points.
- [ ] No "External Knowledge leakage" (e.g., mentioning news from 2024 in a 2026 terminal).
