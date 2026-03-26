import streamlit as st
import json
from address_validator import categorize_indian_address

st.set_page_config(page_title="Indian Address Validator", page_icon="📍", layout="centered")

st.title("📍 Indian Address Validator")
st.markdown("Paste the Google Address Validation API JSON response below to analyze and categorize it.")

json_input = st.text_area("JSON Response", height=300, placeholder='{"result": {"verdict": {...}, "address": {...}, "geocode": {...}}}')

if st.button("Validate Address", type="primary"):
    if not json_input.strip():
        st.warning("Please paste a JSON response first.")
    else:
        try:
            # Parse the JSON input
            api_response = json.loads(json_input)
            
            with st.spinner("Analyzing address..."):
                # Call the validator logic
                result = categorize_indian_address(api_response)
                
            # Extract results
            category = result.get("category", "ERROR")
            score = result.get("score")
            manual = result.get("requires_manual_intervention", True)
            reasons = result.get("reasons", [])
            
            st.divider()
            st.subheader("Validation Results")
            
            # Layout the results using columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if category == "LEVEL_0_COMPLETE":
                    st.success(f"**Category**\n\n{category}")
                elif category == "LEVEL_1_AREA_REACHABLE":
                    st.info(f"**Category**\n\n{category}")
                elif category == "LEVEL_2_WEAK":
                    st.warning(f"**Category**\n\n{category}")
                else:
                    st.error(f"**Category**\n\n{category}")
                    
            with col2:
                st.metric("Score", score if score is not None else "N/A", help="Lower score means better accuracy (0 to 3 scale).")
                
            with col3:
                if manual:
                    st.error("Manual Intervention\n\nRequired")
                else:
                    st.success("Manual Intervention\n\nNot Required")
                    
            st.markdown("### Reasons")
            if reasons:
                for r in reasons:
                    st.markdown(f"- {r}")
            else:
                st.markdown("- No issues found.")
                
            with st.expander("Raw Output Dict"):
                st.json(result)
                
        except json.JSONDecodeError:
            st.error("Invalid JSON format. Please check your syntax and try again.")
        except Exception as e:
            st.error(f"An unexpected error occurred: {str(e)}")
