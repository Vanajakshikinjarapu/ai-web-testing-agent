from playwright.sync_api import sync_playwright, expect
import time
import sys

def test_simple_navigation():
    """
    Simple test to verify Playwright is working
    """
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        
        try:
            # Step 1: Navigate to example.com
            print("Step 1: Navigate to https://example.com")
            page.goto("https://example.com")
            page.wait_for_load_state("networkidle")
            
            # Step 2: Verify page title
            print("Step 2: Verify page title")
            expect(page).to_have_title(lambda title: "Example" in title)
            
            print("✓ Test passed successfully")
            return True
            
        except Exception as e:
            print(f"✗ Test failed: {e}")
            # Take screenshot on failure
            try:
                page.screenshot(path="failure_screenshot.png")
                print("Screenshot saved to failure_screenshot.png")
            except:
                pass
            raise
            
        finally:
            # Cleanup
            context.close()
            browser.close()


if __name__ == "__main__":
    try:
        test_simple_navigation()
        sys.exit(0)
    except Exception as e:
        print(f"Test execution failed: {e}")
        sys.exit(1)
