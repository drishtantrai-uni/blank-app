def categorize_indian_address(api_response: dict):
    try:

        result = api_response.get("result", {})
        verdict = result.get("verdict", {})
        address = result.get("address", {})
        geocode = result.get("geocode", {})

        # --- Extract key signals ---
        input_granularity = verdict.get("inputGranularity")
        geocode_granularity = verdict.get("geocodeGranularity")
        possible_next_action = verdict.get("possibleNextAction", "")

        unconfirmed_types = set(address.get("unconfirmedComponentTypes", []))

        # --- Step 1: Base score (PRIMARY: input granularity) ---
        if input_granularity in ["SUB_PREMISE", "PREMISE"]:
            score = 0
        elif input_granularity in ["ROUTE", "LOCALITY"]:
            score = 1
        elif input_granularity == "ADMINISTRATIVE_AREA":
            score = 2
        else:
            score = 3

        reasons = [f"Input granularity: {input_granularity}"]

        # --- Step 2: Light penalties (secondary signals) ---

        # Building-level uncertainty
        if {"premise", "subpremise"}.intersection(unconfirmed_types):
            score += 0.5
            reasons.append("Building/floor not confirmed")

        # Weak geocode (area-level only)

        if geocode_granularity == "OTHER":
            score += 0.5
            reasons.append("Only area-level geocode")

        # Google suggests correction
        if possible_next_action == "FIX":
            score += 0.5
            reasons.append("Google suggests fix")

        # --- Step 3: Clamp score ---
        score = min(score, 3)
        if possible_next_action == "ACCEPT" and score <1:
            # score = 0
            category = "LEVEL_0_COMPLETE"
        # --- Step 4: Category ---
        elif score <= 1:
            category = "LEVEL_1_AREA_REACHABLE"
        elif score <= 2:
            category = "LEVEL_2_WEAK"
        else:
            category = "LEVEL_3_UNREACHABLE"

        return {
            "category": category,
            "score": round(score, 2),
            "requires_manual_intervention": score >= 1,
            "reasons": reasons
        }

    except Exception as e:
        return {
            "category": "ERROR",
            "score": None,
            "requires_manual_intervention": True,
            "reasons": [str(e)]
        }