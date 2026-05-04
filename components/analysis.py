import streamlit as st
from utils import ai_engine, data_handler

def render_analysis():
    """
    Renders the analysis report with multi-model persistence and enhanced hallucination metrics.
    Allows users to switch between models to compare analysis and separate chat histories.
    """
    selected_articles = st.session_state.get("selected_articles")
    topic = st.session_state.get("current_topic")
    active_model = st.session_state.get("active_model", "Google Gemini")
    
    if not selected_articles:
        st.error("No articles selected for analysis.")
        if st.button("Back"):
            st.session_state.step = 2
            st.rerun()
        return

    # Check if we need to run analysis for the active model
    model_state = st.session_state.model_states[active_model]
    
    if (model_state["analysis"] is None or 
        st.session_state.get("analysis_topic") != topic):
        
        with st.spinner(f"Analyzing market sentiment using {active_model}..."):
            try:
                # Run the analysis for this specific model
                result = ai_engine.analyze_news(selected_articles, provider=active_model)
                st.session_state.model_states[active_model]["analysis"] = result
                st.session_state.analysis_topic = topic
                # Clear chat history for this model when a new topic analysis is run
                st.session_state.model_states[active_model]["chat"] = [] 
            except Exception as e:
                st.error(f"Analysis Failed with {active_model}: {str(e)}")
                st.warning("⚠️ API Call Failed. Showing Fallback/Mock Data for debugging.")
                st.session_state.model_states[active_model]["analysis"] = ai_engine.MOCK_ANALYSIS
                st.session_state.analysis_topic = topic

    # Refresh local result reference
    result = st.session_state.model_states[active_model]["analysis"]
    
    # Header
    st.markdown(f"## 📊 Market Analysis: **{topic}**")
    st.caption(f"Powered by **{active_model}**")
    
    # Sentiment Banner
    sentiment = result.get("sentiment", "Neutral")
    color_map = {
        "Positive": "#4CAF50", 
        "Negative": "#F44336", 
        "Neutral": "#9E9E9E"   
    }
    color = color_map.get(sentiment, "#9E9E9E")
    
    st.markdown(f"""
    <div style="background-color: {color}33; 
                padding: 15px; border-radius: 10px; border-left: 5px solid {color}; margin-bottom: 20px;">
        <h3 style="margin:0; color: {color};">Market Sentiment: {sentiment.upper()}</h3>
    </div>
    """, unsafe_allow_html=True)

    # --- Enhanced Hallucination Report Section ---
    hal_report = result.get("hallucination_report", {})
    if hal_report:
        score = hal_report.get("hallucination_score", 0)
        verdict = hal_report.get("verdict", "No verdict available.")
        findings = hal_report.get("findings", [])
        num_acc = hal_report.get("numerical_accuracy", "N/A")
        ent_prec = hal_report.get("entity_precision", "N/A")
        rel_score = hal_report.get("relevance_score", "N/A")
        
        with st.expander(f"🛡️ Hallucination Audit (Score: {score}/100)", expanded=(score > 30)):
            st.markdown(f"**Verdict:** {verdict}")
            
            # Metric Columns
            m1, m2, m3 = st.columns(3)
            m1.metric("🔢 Numerical Accuracy", f"{num_acc}%")
            m2.metric("🏢 Entity Precision", f"{ent_prec}%")
            m3.metric("🎯 Relevance Score", f"{rel_score}%")
            
            if findings:
                st.markdown("**Potential Hallucinations Identified:**")
                for finding in findings:
                    st.markdown(f"- ⚠️ {finding}")
            else:
                st.success("No significant hallucinations detected by the auditor.")

    # Detailed Summary
    summary_points = result.get("summary", [])
    if isinstance(summary_points, list):
        st.subheader("📝 Executive Summary")
        for point in summary_points:
            st.markdown(f"- {point}")
    else:
        st.markdown(f"<p style='margin-top: 10px; font-size: 1.1em;'>{result.get('summary')}</p>", unsafe_allow_html=True)
    
    # Recommendations
    st.subheader("🎯 Stock Recommendations")
    recs = result.get("recommendations", [])
    
    if recs:
        cols = st.columns(len(recs) if len(recs) <= 3 else 3)
        for i, stock in enumerate(recs):
            col = cols[i % 3]
            with col:
                with st.container(border=True):
                    st.markdown(f"### {stock.get('ticker')}")
                    st.caption(stock.get('company_name'))
                    action = stock.get('action', 'WATCH').upper()
                    action_color = "#4CAF50" if action in ["BUY", "WATCH"] else "#F44336"
                    st.markdown(f"**Action:** <span style='color:{action_color}'>{action}</span>", unsafe_allow_html=True)
                    st.markdown(f"**Est. Price:** ${stock.get('price')}")
                    st.markdown(f"*{stock.get('reasoning')}*")
                    with st.expander("Strategy Details"):
                        st.markdown(f"**Short Term:** {stock.get('short_term_plan', 'N/A')}")
                        st.markdown(f"**Long Term:** {stock.get('long_term_plan', 'N/A')}")
                    if st.button("➕ Add to Portfolio", key=f"add_{active_model}_{stock.get('ticker')}_{i}"):
                        data_handler.add_to_portfolio(stock, topic)
    
    st.markdown("---")
    if st.button("Start New Analysis"):
        st.session_state.step = 1
        st.session_state.current_topic = None
        # Reset all model states for new topic
        for m in st.session_state.model_states:
            st.session_state.model_states[m] = {"analysis": None, "chat": []}
        st.rerun()

    # --- Persistent Contextual Chat Assistant ---
    st.markdown("---")
    st.subheader(f"💬 Chat with {active_model} Analyst")
    st.caption(f"Ask follow-up questions about the {active_model} analysis.")

    # Display chat messages from this model's history
    for idx, message in enumerate(st.session_state.model_states[active_model]["chat"]):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show Audit button only for AI assistant messages
            if message["role"] == "assistant":
                if "audit" in message:
                    # Provide an expander for the existing audit result
                    res = message["audit"]
                    score = res.get("hallucination_score", 0)
                    with st.expander(f"🛡️ Audit Result (Score: {score}/100)"):
                        st.write(f"**Verdict:** {res.get('verdict')}")
                        for f in res.get("findings", []):
                            st.write(f"- ⚠️ {f}")
                else:
                    # Show button to trigger audit
                    if st.button("🛡️ Audit Response", key=f"audit_btn_{active_model}_{idx}"):
                        with st.spinner("Checking for hallucinations..."):
                            # Get the news text for grounding
                            news_text = "\n\n".join([f"{a['headline']}\n{a.get('content', a['snippet'])}" for a in selected_articles])
                            audit_res = ai_engine.get_hallucination_score(news_text, message["content"])
                            # Save back to session state
                            st.session_state.model_states[active_model]["chat"][idx]["audit"] = audit_res
                            st.rerun()

    # Accept user input
    if prompt := st.chat_input(f"Ask {active_model} a question..."):
        # Add user message to specific model chat history
        st.session_state.model_states[active_model]["chat"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner(f"{active_model} is thinking..."):
                response = ai_engine.chat_with_analyst(
                    user_query=prompt,
                    context_data=result,
                    chat_history=st.session_state.model_states[active_model]["chat"],
                    provider=active_model # Ensure chat uses the same provider
                )
                st.markdown(response)
        
        # Add assistant response to history
        st.session_state.model_states[active_model]["chat"].append({"role": "assistant", "content": response})
