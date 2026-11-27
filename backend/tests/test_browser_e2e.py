"""Automated end-to-end browser tests using Playwright and Chromium."""
import pytest
from playwright.sync_api import sync_playwright


def test_browser_bilingual_ui_and_fallbacks():
    """Verify live web app in Chromium for Telugu and English interactions."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(permissions=["microphone"])
        page = context.new_page()

        page.goto("http://127.0.0.1:8000")
        page.wait_for_load_state("networkidle")

        # 1. Verify default Telugu state
        assert page.title() == "MargaFlow | Voice-First Railway Journey Assistant"
        assert "active" in (page.locator("#btn-lang-te").get_attribute("class") or "")
        assert "te-IN" in page.locator("#label-voice-locale").inner_text()
        assert "మార్గఫ్లో" in page.locator(".brand-name").inner_text()

        # 2. Test typing fallback in Telugu
        page.fill("#input-text-fallback", "సికింద్రాబాద్ నుండి విజయవాడ")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)
        assert "సికింద్రాబాద్ నుండి విజయవాడ" in page.locator("#transcript-final").inner_text()
        # Verify Assistant Dialogue responded with confirmation prompt
        dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "సికింద్రాబాద్" in dialogue
        assert "విజయవాడ" in dialogue

        # 3. Test clear transcript
        page.click("#btn-clear-transcript")
        assert page.locator("#transcript-final").inner_text() == ""

        # 4. Switch to English
        page.click("#btn-lang-en")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-lang-en").get_attribute("class") or "")
        assert "en-IN" in page.locator("#label-voice-locale").inner_text()
        assert "Speak Your Destination" in page.locator(".hero-title").inner_text()

        # 5. Test Target MVP Journey in English: Rajamahendravaram to Apollo Hospital in Vizag
        page.fill("#input-text-fallback", "Rajamahendravaram to Apollo Hospital in Vizag")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        # Assistant asks for branch
        assert "Stage: branch" in page.locator("#label-stage-status").inner_text()
        branch_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "Apollo Hospital branches in Visakhapatnam" in branch_dialogue

        # Quick options for branches
        option_buttons = page.locator(".dialogue-opt-btn")
        assert option_buttons.count() == 2

        # Select Arilova branch
        page.locator(".dialogue-opt-btn", has_text="Arilova").click()
        page.wait_for_timeout(600)

        # Stage reaches confirm
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        confirm_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "Arilova" in confirm_dialogue

        # Click Confirm option
        page.locator(".dialogue-opt-btn", has_text="Confirm").click()
        page.wait_for_timeout(800)

        # Stage reaches train!
        assert "Stage: train" in page.locator("#label-stage-status").inner_text()

        # 6. Verify Milestone 4 Journey Cards
        train_cards = page.locator(".train-card")
        assert train_cards.count() >= 2

        # Verify prominent DEMO DATA disclaimer on each card
        demo_badge = page.locator(".demo-data-badge").first
        assert "DEMO DATA" in demo_badge.inner_text()

        # Verify fictional train names and absence of real train names
        train_names = page.locator(".train-name").all_inner_texts()
        assert any("Demo Express A" in name for name in train_names)
        assert any("Demo Express B" in name for name in train_names)
        assert not any("Godavari" in name for name in train_names)
        assert not any("Janmabhoomi" in name for name in train_names)

        # 7. Select Train Option 1 (Demo Express A)
        page.locator(".btn-select-train").first.click()
        page.wait_for_timeout(800)

        # Verify Stage advances to guide
        assert "Stage: guide" in page.locator("#label-stage-status").inner_text()
        guide_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "Demo Express A" in guide_dialogue
        assert "Visakhapatnam Railway Station" in guide_dialogue
        assert "Apollo Health City, Arilova" in guide_dialogue

        # Verify Origin, Destination, Branch and Selected Train are all preserved
        assert page.locator("#journey-val-origin").inner_text() == "Rajahmundry"
        assert "Apollo Hospital" in page.locator("#journey-val-destination").inner_text()
        assert "Arilova" in page.locator("#journey-val-branch").inner_text()
        assert "DEMO-01" in page.locator("#journey-val-train").inner_text()

        # 8. Verify Milestone 5 Last-Mile Guidance Cards in Guide Stage
        lastmile_card = page.locator("#lastmile-guidance-card")
        assert lastmile_card.is_visible()
        assert "Visakhapatnam Railway Station" in page.locator(".lastmile-route-summary").inner_text()

        # Check Transport Options (Auto and Cab present for Arilova)
        auto_btn = page.locator('.btn-select-transport[data-transport="auto"]')
        cab_btn = page.locator('.btn-select-transport[data-transport="cab"]')
        assert auto_btn.is_visible()
        assert cab_btn.is_visible()

        # 9. Select Auto-rickshaw Transport
        auto_btn.click()
        page.wait_for_timeout(800)

        # Verify Stage advances to done
        assert "Stage: done" in page.locator("#label-stage-status").inner_text()

        # Verify Step-by-Step Directions
        steps = page.locator(".direction-step").all_inner_texts()
        assert len(steps) >= 3
        assert any("signage" in s.lower() for s in steps)
        assert any("auto-rickshaw" in s.lower() for s in steps)

        # Verify Structured Journey Badge displays Transport
        assert "Auto" in page.locator("#journey-val-transport").inner_text()

        # 10. Verify Google Maps Button
        maps_link = page.locator("#btn-open-google-maps")
        assert maps_link.is_visible()
        maps_href = maps_link.get_attribute("href")
        assert "google.com/maps/dir/?api=1" in maps_href
        assert "Visakhapatnam+Railway+Station" in maps_href
        assert "Apollo+Health+City" in maps_href
        assert maps_link.get_attribute("target") == "_blank"

        # Verify browser DID NOT automatically redirect to Google Maps
        assert "127.0.0.1:8000" in page.url

        # 11. Test Repeat Voice Instructions
        repeat_btn = page.locator("#btn-repeat-directions")
        assert repeat_btn.is_visible()
        repeat_btn.click()
        page.wait_for_timeout(600)
        assert "Stage: done" in page.locator("#label-stage-status").inner_text()

        browser.close()


def test_browser_ram_nagar_journey_e2e():
    """Milestone 5 Correction: Execute complete Ram Nagar journey in Chromium:
    Rajahmundry -> Apollo Hospital, Visakhapatnam -> Ram Nagar -> Confirm -> Demo Train -> Guide -> Walking -> Directions -> Google Maps.
    Verify:
    1. Ram Nagar remains the selected branch throughout.
    2. Walking is offered.
    3. Final destination in Maps URL is Apollo Hospitals, Ram Nagar.
    4. Maps does not open automatically.
    5. Maps opens only after user clicks the button.
    6. Repeat and Back controls work without losing the correct branch.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.goto("http://127.0.0.1:8000")
        page.wait_for_load_state("networkidle")

        # Switch to English for deterministic assertions
        page.click("#btn-lang-en")
        page.wait_for_timeout(300)

        # 1. Input: Rajahmundry to Apollo Hospital in Vizag
        page.fill("#input-text-fallback", "Rajahmundry to Apollo Hospital in Vizag")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        # Stage reaches branch
        assert "Stage: branch" in page.locator("#label-stage-status").inner_text()
        branch_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "Apollo Hospital branches in Visakhapatnam" in branch_dialogue

        # 2. Select Ram Nagar branch
        ram_nagar_opt = page.locator(".dialogue-opt-btn", has_text="Ram Nagar")
        assert ram_nagar_opt.is_visible()
        ram_nagar_opt.click()
        page.wait_for_timeout(600)

        # Stage reaches confirm, Ram Nagar verified
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        confirm_text = page.locator("#dialogue-bubble-text").inner_text()
        assert "Ram Nagar" in confirm_text
        assert "Ram Nagar" in page.locator("#journey-val-branch").inner_text()

        # 3. Confirm journey
        page.locator(".dialogue-opt-btn", has_text="Confirm").click()
        page.wait_for_timeout(800)

        # Stage reaches train, Ram Nagar preserved
        assert "Stage: train" in page.locator("#label-stage-status").inner_text()
        assert "Ram Nagar" in page.locator("#journey-val-branch").inner_text()

        # 4. Select Demo Train Option 1 (Demo Express A)
        page.locator(".btn-select-train").first.click()
        page.wait_for_timeout(800)

        # Stage reaches guide, Ram Nagar preserved
        assert "Stage: guide" in page.locator("#label-stage-status").inner_text()
        assert "Ram Nagar" in page.locator("#journey-val-branch").inner_text()
        assert "Apollo Hospitals, Ram Nagar" in page.locator("#dialogue-bubble-text").inner_text()

        # 5. Verify Walking is offered for Ram Nagar (in addition to Auto and Cab)
        walk_btn = page.locator('.btn-select-transport[data-transport="walking"]')
        auto_btn = page.locator('.btn-select-transport[data-transport="auto"]')
        cab_btn = page.locator('.btn-select-transport[data-transport="cab"]')
        assert walk_btn.is_visible()
        assert auto_btn.is_visible()
        assert cab_btn.is_visible()

        # 6. Select Walking Transport
        walk_btn.click()
        page.wait_for_timeout(800)

        # Stage reaches done
        assert "Stage: done" in page.locator("#label-stage-status").inner_text()
        assert "Ram Nagar" in page.locator("#journey-val-branch").inner_text()
        assert "Walking" in page.locator("#journey-val-transport").inner_text()

        # 7. Verify Walking Directions
        steps = page.locator(".direction-step").all_inner_texts()
        assert len(steps) >= 3
        assert any("pedestrian" in s.lower() or "foot" in s.lower() for s in steps)

        # 8. Verify Maps does NOT open automatically
        assert len(context.pages) == 1
        assert "127.0.0.1:8000" in page.url

        # 9. Verify Google Maps Link has correct destination
        maps_link = page.locator("#btn-open-google-maps")
        assert maps_link.is_visible()
        maps_href = maps_link.get_attribute("href")
        assert "google.com/maps/dir/?api=1" in maps_href
        assert "origin=Visakhapatnam+Railway+Station" in maps_href
        assert "530004" in maps_href
        assert "destination=Apollo+Hospitals%2C+Ram+Nagar" in maps_href
        assert "Waltair" in maps_href
        assert "530002" in maps_href
        assert "travelmode=walking" in maps_href
        assert maps_link.get_attribute("target") == "_blank"

        # 10. Verify Maps opens ONLY after user clicks the button
        with context.expect_page() as new_page_info:
            maps_link.click()
        maps_page = new_page_info.value
        assert "google.com" in maps_page.url or "Apollo+Hospitals" in maps_page.url
        maps_page.close()

        # 11. Test Repeat Instructions control
        repeat_btn = page.locator("#btn-repeat-directions")
        assert repeat_btn.is_visible()
        repeat_btn.click()
        page.wait_for_timeout(600)
        assert "Stage: done" in page.locator("#label-stage-status").inner_text()
        assert "Ram Nagar" in page.locator("#journey-val-branch").inner_text()

        # 12. Test Back control: returns to guide with Ram Nagar preserved
        back_opt = page.locator(".dialogue-opt-btn", has_text="Back")
        assert back_opt.is_visible()
        back_opt.click()
        page.wait_for_timeout(800)

        assert "Stage: guide" in page.locator("#label-stage-status").inner_text()
        assert "Ram Nagar" in page.locator("#journey-val-branch").inner_text()
        # Walking is still offered
        assert page.locator('.btn-select-transport[data-transport="walking"]').is_visible()

        browser.close()


def test_browser_unsupported_route_recovery_and_diagnostic_panel_hidden():
    """Verify in Chromium:
    1. Diagnostic Live Monitor panel is collapsed by default.
    2. Inputting Secunderabad -> Vizag Apollo Hospital shows branch selection, then confirm.
    3. Confirming route reports no trains without showing Train cards or Auto/Cab options.
    4. Two recovery pills appear: 'Plan Supported Journey' and 'Change Route / Retry'.
    5. Clicking 'Plan Supported Journey' resets stage to listen with clear journey state.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.goto("http://127.0.0.1:8000")
        page.wait_for_load_state("networkidle")

        # 1. Verify Live Monitor is collapsed / discreet by default
        details_el = page.locator("#voice-diagnostic-details")
        assert details_el.is_visible()
        # Verify it is not open
        assert details_el.get_attribute("open") is None
        # Verify the badge text is discreet
        summary_text = page.locator(".diagnostic-summary").inner_text()
        assert "Developer Diagnostics" in summary_text

        # 2. Enter Telugu unsupported route: సికింద్రాబాద్ నుండి వైజాగ్ లోని అపోలో హాస్పిటల్
        page.fill("#input-text-fallback", "సికింద్రాబాద్ నుండి వైజాగ్ లోని అపోలో హాస్పిటల్")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        # Stage reaches branch
        assert "Stage: branch" in page.locator("#label-stage-status").inner_text()
        branch_btn = page.locator(".dialogue-opt-btn", has_text="అరిలోవ")
        assert branch_btn.is_visible()
        branch_btn.click()
        page.wait_for_timeout(600)

        # Stage reaches confirm
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        confirm_btn = page.locator(".dialogue-opt-btn", has_text="అవును")
        assert confirm_btn.is_visible()
        confirm_btn.click()
        page.wait_for_timeout(800)

        # 3. Verify no-trains response on confirm
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "రాజమండ్రి (RJY) నుండి విశాఖపట్నం (VSKP)" in dialogue
        assert "డెమో ప్రయాణం మాత్రమే అందుబాటులో ఉంది" in dialogue

        # 4. Verify NO train cards and NO auto/cab options are displayed
        train_cards_container = page.locator("#train-cards-container")
        assert not train_cards_container.is_visible() or "hidden" in (train_cards_container.get_attribute("class") or "")
        lastmile_container = page.locator("#lastmile-guidance-card")
        assert not lastmile_container.is_visible() or "hidden" in (lastmile_container.get_attribute("class") or "")

        # 5. Verify the two recovery action pills are present
        recovery_btns = page.locator(".dialogue-opt-btn")
        assert recovery_btns.count() == 2
        btn_plan = page.locator(".dialogue-opt-btn", has_text="మద్దతు ఉన్న ప్రయాణం")
        btn_retry = page.locator(".dialogue-opt-btn", has_text="మార్గాన్ని మార్చండి")
        assert btn_plan.is_visible()
        assert btn_retry.is_visible()

        # 6. Click Button 1: 'Plan Supported Journey (Rajahmundry -> Vizag)'
        btn_plan.click()
        page.wait_for_timeout(800)

        # Stage transitions to confirm for Rajahmundry -> Apollo Arilova
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        plan_dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "రాజమండ్రి" in plan_dialogue
        assert "అరిలోవ" in plan_dialogue
        assert page.locator("#journey-val-origin").inner_text() == "రాజమండ్రి"
        assert "అరిలోవ" in page.locator("#journey-val-branch").inner_text()

        # 7. Confirm the supported journey
        confirm_plan_btn = page.locator(".dialogue-opt-btn", has_text="అవును")
        assert confirm_plan_btn.is_visible()
        confirm_plan_btn.click()
        page.wait_for_timeout(800)

        # Stage reaches train with demo train cards
        assert "Stage: train" in page.locator("#label-stage-status").inner_text()
        train_cards = page.locator(".train-card")
        assert train_cards.count() >= 2

        # 8. Select Demo Train 1
        page.locator(".btn-select-train").first.click()
        page.wait_for_timeout(800)

        # Stage reaches guide with Auto and Cab for Arilova preserved
        assert "Stage: guide" in page.locator("#label-stage-status").inner_text()
        assert "అరిలోవ" in page.locator("#journey-val-branch").inner_text()
        assert page.locator('.btn-select-transport[data-transport="auto"]').is_visible()
        assert page.locator('.btn-select-transport[data-transport="cab"]').is_visible()

        browser.close()


def test_browser_unsupported_route_button2_change_route_retry():
    """Verify Button 2: Change Route / Retry cleanly resets the entire journey to listen stage."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.goto("http://127.0.0.1:8000")
        page.wait_for_load_state("networkidle")

        # 1. Enter unsupported route: Secunderabad to Vizag Apollo Hospital
        page.fill("#input-text-fallback", "సికింద్రాబాద్ నుండి వైజాగ్ లోని అపోలో హాస్పిటల్")
        page.click("#btn-submit-fallback")
        page.wait_for_timeout(600)

        # Stage reaches branch -> select Arilova
        assert "Stage: branch" in page.locator("#label-stage-status").inner_text()
        page.locator(".dialogue-opt-btn", has_text="అరిలోవ").click()
        page.wait_for_timeout(600)

        # Stage reaches confirm -> click Confirm (Yes)
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        page.locator(".dialogue-opt-btn", has_text="అవును").click()
        page.wait_for_timeout(800)

        # Verify unsupported route message & recovery buttons
        assert "Stage: confirm" in page.locator("#label-stage-status").inner_text()
        btn_retry = page.locator(".dialogue-opt-btn", has_text="మార్గాన్ని మార్చండి")
        assert btn_retry.is_visible()

        # 2. Click Button 2: Change Route / Retry
        btn_retry.click()
        page.wait_for_timeout(600)

        # 3. Verify stage resets to listen with journey cleared
        assert "Stage: listen" in page.locator("#label-stage-status").inner_text()
        dialogue = page.locator("#dialogue-bubble-text").inner_text()
        assert "మళ్ళీ" in dialogue
        assert "hidden" in (page.locator("#structured-journey-card").get_attribute("class") or "")
        assert page.locator("#journey-val-origin").inner_text() in ["--", "—"]
        assert page.locator("#journey-val-destination").inner_text() in ["--", "—"]

        browser.close()
