"""Verification script for Milestone 3 focused scenarios in the live browser."""
import sys
from playwright.sync_api import sync_playwright

def run_verification():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(permissions=["microphone"])
        page = context.new_page()

        results = {}

        print("Navigating to http://127.0.0.1:8000 ...")
        page.goto("http://127.0.0.1:8000")
        page.wait_for_load_state("networkidle")

        # -------------------------------------------------------------
        # SCENARIO 1: Telugu origin and destination
        # -------------------------------------------------------------
        print("\n--- Running Scenario 1: సికింద్రాబాద్ నుండి విశాఖపట్నం ---")
        page.fill("#input-text-fallback", "సికింద్రాబాద్ నుండి విశాఖపట్నం")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        stage_text = page.locator("#label-stage-status").inner_text()
        dialogue = page.locator("#dialogue-bubble-text").inner_text()
        orig_val = page.locator("#journey-val-origin").inner_text()
        dest_val = page.locator("#journey-val-destination").inner_text()

        s1_passed = (
            "confirm" in stage_text.lower()
            and "సికింద్రాబాద్" in orig_val
            and "విశాఖపట్నం" in dest_val
            and "సికింద్రాబాద్" in dialogue
            and "విశాఖపట్నం" in dialogue
        )
        results["Scenario 1 (Telugu extraction)"] = {
            "passed": s1_passed,
            "stage": stage_text,
            "origin": orig_val,
            "destination": dest_val,
            "dialogue_snippet": dialogue[:60] + "..."
        }
        print("Scenario 1 Result:", s1_passed)

        # -------------------------------------------------------------
        # SCENARIO 2: Secunderabad to Apollo Hospital in Vizag (Ambiguity)
        # -------------------------------------------------------------
        print("\n--- Running Scenario 2: Secunderabad to Apollo Hospital in Vizag ---")
        # Switch to English for clarity
        page.click("#btn-lang-en")
        page.wait_for_timeout(300)

        page.fill("#input-text-fallback", "Secunderabad to Apollo Hospital in Vizag")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        s2_stage = page.locator("#label-stage-status").inner_text()
        s2_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        option_btns = page.locator(".dialogue-opt-btn")
        option_count = option_btns.count()
        option_texts = [option_btns.nth(i).inner_text() for i in range(option_count)]

        has_arilova = any("Arilova" in t for t in option_texts)
        has_ram_nagar = any("Ram Nagar" in t for t in option_texts)

        s2_passed = (
            "branch" in s2_stage.lower()
            and "Apollo Hospital branches in Visakhapatnam" in s2_dialogue
            and has_arilova
            and has_ram_nagar
        )
        results["Scenario 2 (Ambiguous Apollo branches)"] = {
            "passed": s2_passed,
            "stage": s2_stage,
            "branches_displayed": option_texts,
        }
        print("Scenario 2 Result:", s2_passed)

        # -------------------------------------------------------------
        # SCENARIO 3: Select Apollo Health City, Arilova
        # -------------------------------------------------------------
        print("\n--- Running Scenario 3: Select Arilova branch ---")
        # Click the Arilova option pill
        page.locator(".dialogue-opt-btn", has_text="Arilova").click()
        page.wait_for_timeout(600)

        s3_stage = page.locator("#label-stage-status").inner_text()
        s3_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        s3_orig = page.locator("#journey-val-origin").inner_text()
        s3_branch = page.locator("#journey-val-branch").inner_text()

        s3_passed = (
            "confirm" in s3_stage.lower()
            and s3_orig == "Secunderabad"  # Origin preserved!
            and "Arilova" in s3_branch
            and "Arilova" in s3_dialogue
        )
        results["Scenario 3 (Arilova selected, origin preserved)"] = {
            "passed": s3_passed,
            "stage": s3_stage,
            "preserved_origin": s3_orig,
            "branch": s3_branch,
        }
        print("Scenario 3 Result:", s3_passed)

        # -------------------------------------------------------------
        # SCENARIO 4: Repeat and select Apollo Hospitals, Ram Nagar
        # -------------------------------------------------------------
        print("\n--- Running Scenario 4: Select Ram Nagar branch ---")
        # Restart
        page.click("#btn-voice-restart")
        page.wait_for_timeout(400)

        # Re-enter
        page.fill("#input-text-fallback", "Secunderabad to Apollo Hospital in Vizag")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        # Click Ram Nagar option pill
        page.locator(".dialogue-opt-btn", has_text="Ram Nagar").click()
        page.wait_for_timeout(600)

        s4_stage = page.locator("#label-stage-status").inner_text()
        s4_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        s4_orig = page.locator("#journey-val-origin").inner_text()
        s4_branch = page.locator("#journey-val-branch").inner_text()

        s4_passed = (
            "confirm" in s4_stage.lower()
            and s4_orig == "Secunderabad"  # Origin preserved!
            and "Ram Nagar" in s4_branch
            and "Ram Nagar" in s4_dialogue
        )
        results["Scenario 4 (Ram Nagar selected, origin preserved)"] = {
            "passed": s4_passed,
            "stage": s4_stage,
            "preserved_origin": s4_orig,
            "branch": s4_branch,
        }
        print("Scenario 4 Result:", s4_passed)

        # -------------------------------------------------------------
        # SCENARIO 5: Unexpected answer during branch selection
        # -------------------------------------------------------------
        print("\n--- Running Scenario 5: Unexpected answer during branch selection ---")
        # Re-enter ambiguity
        page.fill("#input-text-fallback", "Secunderabad to Apollo Hospital in Vizag")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        # In branch stage, enter unexpected answer
        page.fill("#input-text-fallback", "Guntur")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        s5_stage = page.locator("#label-stage-status").inner_text()
        s5_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        s5_orig = page.locator("#journey-val-origin").inner_text()
        s5_dest = page.locator("#journey-val-destination").inner_text()

        s5_passed = (
            "branch" in s5_stage.lower()  # Still in branch stage
            and "valid branch" in s5_dialogue.lower()
            and s5_orig == "Secunderabad"  # Journey preserved!
            and "Apollo Hospital" in s5_dest
        )
        results["Scenario 5 (Unexpected branch answer handled gracefully)"] = {
            "passed": s5_passed,
            "stage": s5_stage,
            "dialogue": s5_dialogue,
            "preserved_origin": s5_orig,
            "preserved_destination": s5_dest,
        }
        print("Scenario 5 Result:", s5_passed)

        # -------------------------------------------------------------
        # SCENARIO 6: Confirmation stage - Yes, Retry, Back, Restart
        # -------------------------------------------------------------
        print("\n--- Running Scenario 6: Test Back, Retry, Restart, Yes in Confirmation ---")
        # First resolve branch to get to confirm stage
        page.locator(".dialogue-opt-btn", has_text="Arilova").click()
        page.wait_for_timeout(600)
        assert "confirm" in page.locator("#label-stage-status").inner_text().lower()

        # 6a. Test BACK: Should return to branch stage with options
        page.locator(".dialogue-opt-btn", has_text="Back").click()
        page.wait_for_timeout(600)
        s6_back_stage = page.locator("#label-stage-status").inner_text()
        s6_back_options = page.locator(".dialogue-opt-btn").count()
        s6_back_passed = "branch" in s6_back_stage.lower() and s6_back_options == 2

        # Return to confirm
        page.locator(".dialogue-opt-btn", has_text="Arilova").click()
        page.wait_for_timeout(600)

        # 6b. Test RETRY: Should clear journey and return to listen stage
        page.locator(".dialogue-opt-btn", has_text="Retry").click()
        page.wait_for_timeout(600)
        s6_retry_stage = page.locator("#label-stage-status").inner_text()
        s6_retry_card_hidden = page.locator("#structured-journey-card").get_attribute("class")
        s6_retry_passed = "listen" in s6_retry_stage.lower() and "hidden" in (s6_retry_card_hidden or "")

        # Re-create journey
        page.fill("#input-text-fallback", "Secunderabad to Visakhapatnam")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)
        assert "confirm" in page.locator("#label-stage-status").inner_text().lower()

        # 6c. Test RESTART: Should reset state to listen
        page.click("#btn-voice-restart")
        page.wait_for_timeout(600)
        s6_restart_stage = page.locator("#label-stage-status").inner_text()
        s6_restart_passed = "listen" in s6_restart_stage.lower()

        # Re-create journey
        page.fill("#input-text-fallback", "Secunderabad to Visakhapatnam")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)
        assert "confirm" in page.locator("#label-stage-status").inner_text().lower()

        # 6d. Test YES / Confirm: Should advance to train stage
        page.locator(".dialogue-opt-btn", has_text="Confirm").click()
        page.wait_for_timeout(600)
        s6_yes_stage = page.locator("#label-stage-status").inner_text()
        s6_yes_passed = "train" in s6_yes_stage.lower()

        s6_all_passed = s6_back_passed and s6_retry_passed and s6_restart_passed and s6_yes_passed
        results["Scenario 6 (Back, Retry, Restart, Yes)"] = {
            "passed": s6_all_passed,
            "back_stage": s6_back_stage,
            "retry_stage": s6_retry_stage,
            "restart_stage": s6_restart_stage,
            "yes_stage": s6_yes_stage,
        }
        print("Scenario 6 Result:", s6_all_passed)

        # -------------------------------------------------------------
        # SCENARIO 7: Quick-option pills verification
        # -------------------------------------------------------------
        print("\n--- Running Scenario 7: Quick-option pills payload verification ---")
        # Intercept network requests to /api/turn
        captured_requests = []
        def handle_request(req):
            if "/api/turn" in req.url and req.method == "POST":
                captured_requests.append(req.post_data_json)
        page.on("request", handle_request)

        # Reset and enter Apollo ambiguity
        page.click("#btn-voice-restart")
        page.wait_for_timeout(400)
        page.fill("#input-text-fallback", "Secunderabad to Apollo Hospital in Vizag")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        captured_requests.clear()

        # Click Arilova option pill
        page.locator(".dialogue-opt-btn", has_text="Arilova").click()
        page.wait_for_timeout(600)

        # Verify payload sent for Arilova pill
        req1 = captured_requests[-1] if captured_requests else {}
        pill_branch_value = req1.get("text", "")
        pill_stage = req1.get("stage", "")

        # Now click Confirm pill
        captured_requests.clear()
        page.locator(".dialogue-opt-btn", has_text="Confirm").click()
        page.wait_for_timeout(600)

        req2 = captured_requests[-1] if captured_requests else {}
        pill_confirm_action = req2.get("action", "")

        s7_passed = (
            "Arilova" in pill_branch_value
            and pill_stage == "branch"
            and pill_confirm_action == "confirm"
        )
        results["Scenario 7 (Quick-option pills network verification)"] = {
            "passed": s7_passed,
            "branch_pill_sent": pill_branch_value,
            "confirm_pill_action": pill_confirm_action,
        }
        print("Scenario 7 Result:", s7_passed)

        # -------------------------------------------------------------
        # SCENARIO 8: Typing fallback and Telugu microphone check
        # -------------------------------------------------------------
        print("\n--- Running Scenario 8: Typing fallback and microphone check ---")
        # Switch back to Telugu
        page.click("#btn-lang-te")
        page.wait_for_timeout(400)

        # 8a. Typing fallback test
        page.fill("#input-text-fallback", "విజయవాడ నుండి గుంటూరు")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)
        te_stage = page.locator("#label-stage-status").inner_text()
        te_orig = page.locator("#journey-val-origin").inner_text()
        te_dest = page.locator("#journey-val-destination").inner_text()
        s8_typing_passed = "విజయవాడ" in te_orig and "గుంటూరు" in te_dest

        # 8b. Microphone button check
        mic_info = page.evaluate('''() => {
            const hasSR = Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
            const vs = window.voiceService;
            return {
                speechRecognitionAvailable: hasSR,
                recognitionLang: vs && vs.recognition ? vs.recognition.lang : null,
                status: vs ? vs.status : null
            };
        }''')
        print("Microphone Engine in Chromium:", mic_info)

        # Click Mic button in browser
        mic_btn = page.locator("#btn-mic-main")
        mic_btn.click()
        page.wait_for_timeout(500)
        mic_class = mic_btn.get_attribute("class") or ""
        print("Mic button class after click:", mic_class)

        s8_passed = s8_typing_passed and mic_info.get("speechRecognitionAvailable") is True
        results["Scenario 8 (Typing fallback & Mic API)"] = {
            "passed": s8_passed,
            "typing_fallback_origin": te_orig,
            "typing_fallback_destination": te_dest,
            "speech_recognition_available": mic_info.get("speechRecognitionAvailable"),
            "recognition_lang": mic_info.get("recognitionLang"),
        }
        print("Scenario 8 Result:", s8_passed)

        browser.close()

        print("\n================ FINAL VERIFICATION RESULTS ================")
        all_passed = all(v["passed"] for v in results.values())
        for name, data in results.items():
            print(f"[{'PASS' if data['passed'] else 'FAIL'}] {name}: {data}")
        print("ALL SCENARIOS PASSED:", all_passed)
        if not all_passed:
            sys.exit(1)

if __name__ == "__main__":
    run_verification()
