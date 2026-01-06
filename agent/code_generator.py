"""
Playwright Code Generator - Converts parsed test plans into executable Playwright code
"""
from typing import Dict, List, Any
from textwrap import dedent, indent

from agent.utils import logger


class PlaywrightCodeGenerator:
    """Generates Playwright Python test code from parsed test plans"""
    
    def __init__(self):
        self.indent_size = 4
    
    def generate(self, parsed_plan: Dict[str, Any]) -> str:
        """
        Generate complete Playwright test code
        
        Args:
            parsed_plan: Parsed test plan from instruction parser
            
        Returns:
            Complete Python test code as string
        """
        test_name = parsed_plan.get("test_name", "generated_test")
        url = parsed_plan.get("url")
        actions = parsed_plan.get("actions", [])
        
        # Generate imports
        imports = self._generate_imports()
        
        # Generate test function
        test_function = self._generate_test_function(test_name, url, actions)
        
        # Combine all parts
        code = f"{imports}\n\n{test_function}"
        
        logger.info(f"Generated Playwright code with {len(actions)} actions")
        return code
    
    def _generate_imports(self) -> str:
        """Generate import statements"""
        return dedent("""
            # -*- coding: utf-8 -*-
            from playwright.sync_api import sync_playwright, expect
            import time
            import sys
            import io
            
            # Fix Windows console encoding
            if sys.platform == 'win32':
                sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        """).strip()
    
    def _generate_test_function(self, test_name: str, url: str, actions: List[Dict]) -> str:
        """Generate the main test function"""
        
        # Sanitize function name
        func_name = "test_" + "".join(c if c.isalnum() else "_" for c in test_name.lower())[:50]
        
        # Generate action code
        action_code = self._generate_actions(actions, url)
        
        # Header
        header = dedent(f'''
            def {func_name}():
                """
                {test_name}
                """
                with sync_playwright() as p:
                    # Launch browser
                    browser = p.chromium.launch(headless=True)
                    context = browser.new_context(viewport={{"width": 1280, "height": 720}})
                    page = context.new_page()
                    
                    try:
        ''').strip()
        
        # Body (Actions) - Indent by 12 spaces
        indented_actions = indent(action_code, " " * 12)
        
        # Footer (Success/Error handling) - Indent by 12 spaces explicitly
        footer_content = dedent('''
            print("[PASS] Test passed successfully")
            return True
            
        except Exception as e:
            print(f"[FAIL] Test failed: {e}")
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
        ''').strip()
        
        # We need to indent the footer to match the 'try' block (which is at 8 spaces, but content inside is 12)
        # Wait, 'except' matches 'try' at 8 spaces. 'print' inside 'try' is 12.
        # The footer_content above is dedented, so 'print' is at 0, 'except' is at 0.
        # 'print' should be at 12. 'except' should be at 8.
        # This is mixed indentation. dedent flattens it based on 'print'.
        
        # Let's write footer manually with correct relative indentation
        footer = dedent('''
            print("[PASS] Test passed successfully")
            return True
            
        except Exception as e:
            print(f"[FAIL] Test failed: {{e}}")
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
        ''')
        
        # Fix indentation:
        # The 'footer' string above results in:
        # print... (at 0)
        # return... (at 0)
        # except... (at 0)
        
        # We want:
        #             print... (12)
        #         except... (8)
        
        # Easier to separate success block and except/finally blocks
        
        success_block = indent(dedent('''
            print("[PASS] Test passed successfully")
            return True
        ''').strip(), " " * 12)
        
        except_block = indent(dedent('''
            except Exception as e:
                print(f"[FAIL] Test failed: {e}")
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
        ''').strip(), " " * 8)

        # Main execution block
        main_block = dedent(f'''
            if __name__ == "__main__":
                try:
                    {func_name}()
                    sys.exit(0)
                except Exception as e:
                    print(f"Test execution failed: {{e}}")
                    sys.exit(1)
        ''')
        
        return f"{header}\n{indented_actions}\n{success_block}\n\n{except_block}\n\n\n{main_block}"
    
    def _generate_actions(self, actions: List[Dict], initial_url: str = None) -> str:
        """Generate code for all actions"""
        code_lines = []
        
        # Add initial navigation if URL provided
        if initial_url:
            code_lines.append(f'print("Navigating to {initial_url}...")')
            code_lines.append(f'page.goto("{initial_url}")')
            code_lines.append('page.wait_for_load_state("networkidle")')
            code_lines.append('')
        
        for i, action in enumerate(actions, 1):
            action_type = action.get("action_type", "")
            target = action.get("target", "")
            value = action.get("value")
            assertion_type = action.get("assertion_type")
            description = action.get("description", f"Action {i}")
            
            code_lines.append(f'# Step {i}: {description}')
            code_lines.append(f'print("Step {i}: {description}")')
            
            if action_type == "navigate":
                code_lines.extend(self._generate_navigate(target))
            elif action_type == "click":
                code_lines.extend(self._generate_click(target))
            elif action_type == "type":
                code_lines.extend(self._generate_type(target, value))
            elif action_type == "select":
                code_lines.extend(self._generate_select(target, value))
            elif action_type == "wait":
                code_lines.extend(self._generate_wait(target))
            elif action_type == "assert":
                code_lines.extend(self._generate_assertion(assertion_type, target, value))
            
            code_lines.append('')
        
        return '\n'.join(code_lines)
    
    def _generate_navigate(self, target: str) -> List[str]:
        """Generate navigation code"""
        if target.startswith("http"):
            return [
                f'page.goto("{target}")',
                'page.wait_for_load_state("networkidle")'
            ]
        else:
            return [f'# Navigate to {target} (URL not specified)']
    
    def _generate_click(self, target: str) -> List[str]:
        """Generate click action code"""
        selector = self._generate_selector(target)
        return [
            f'# Click: {target}',
            f'element = page.locator({selector})',
            'element.wait_for(state="visible", timeout=10000)',
            'element.click()',
            'time.sleep(0.5)  # Brief wait after click'
        ]
    
    def _generate_type(self, target: str, value: str) -> List[str]:
        """Generate type/input action code"""
        selector = self._generate_selector(target)
        safe_value = value or "test_input"
        return [
            f'# Type into: {target}',
            f'element = page.locator({selector})',
            'element.wait_for(state="visible", timeout=10000)',
            'element.clear()',
            f'element.fill("{safe_value}")',
            'time.sleep(0.3)  # Brief wait after typing'
        ]
    
    def _generate_select(self, target: str, value: str) -> List[str]:
        """Generate select dropdown action code"""
        selector = self._generate_selector(target)
        safe_value = value or "option1"
        return [
            f'# Select from: {target}',
            f'element = page.locator({selector})',
            'element.wait_for(state="visible", timeout=10000)',
            f'element.select_option("{safe_value}")'
        ]
    
    def _generate_wait(self, target: str) -> List[str]:
        """Generate wait action code"""
        if target:
            selector = self._generate_selector(target)
            return [
                f'# Wait for: {target}',
                f'page.locator({selector}).wait_for(state="visible", timeout=10000)'
            ]
        else:
            return ['time.sleep(2)  # Wait']
    
    def _generate_assertion(self, assertion_type: str, target: str, value: str) -> List[str]:
        """Generate assertion code"""
        lines = []
        
        if assertion_type == "visible":
            selector = self._generate_selector(target)
            lines.extend([
                f'# Assert visible: {target}',
                f'element = page.locator({selector})',
                'expect(element).to_be_visible()'
            ])
        
        elif assertion_type == "text_contains":
            selector = self._generate_selector(target)
            safe_value = value or "text"
            lines.extend([
                f'# Assert text contains: {safe_value}',
                f'element = page.locator({selector})',
                f'expect(element).to_contain_text("{safe_value}")'
            ])
        
        elif assertion_type == "url_contains":
            safe_value = value or "/"
            lines.extend([
                f'# Assert URL contains: {safe_value}',
                f'expect(page).to_have_url(lambda url: "{safe_value}" in url)'
            ])
        
        elif assertion_type == "enabled":
            selector = self._generate_selector(target)
            lines.extend([
                f'# Assert enabled: {target}',
                f'element = page.locator({selector})',
                'expect(element).to_be_enabled()'
            ])
        
        elif assertion_type == "element_count":
            selector = self._generate_selector(target)
            count = int(value) if value and value.isdigit() else 1
            lines.extend([
                f'# Assert element count: {count}',
                f'elements = page.locator({selector})',
                f'expect(elements).to_have_count({count})'
            ])
        
        else:
            lines.append(f'# Assertion type "{assertion_type}" not implemented')
        
        return lines
    
    def _generate_selector(self, target: str) -> str:
        """
        Generate Playwright selector from target description
        Uses multiple strategies to find elements
        """
        if not target:
            return '"body"'
        
        target_lower = target.lower()
        
        # Check for explicit selectors
        if "id=" in target_lower or "#" in target:
            # Extract ID
            if "#" in target:
                id_val = target.split("#")[1].split()[0]
                return f'"#{id_val}"'
        
        if "class=" in target_lower or "." in target:
            # Extract class
            if "." in target:
                class_val = target.split(".")[1].split()[0]
                return f'".{class_val}"'
        
        # Check for common element types
        if "button" in target_lower:
            # Try to extract button text
            if "'" in target or '"' in target:
                import re
                text_match = re.search(r"['\"]([^'\"]+)['\"]", target)
                if text_match:
                    text = text_match.group(1)
                    return f'"button:has-text(\\"{text}\\")"'
            
            # Common button keywords
            if "submit" in target_lower:
                return '"button[type=\\"submit\\"], input[type=\\"submit\\"]"'
            elif "login" in target_lower:
                return '"button:has-text(\\"Login\\"), button:has-text(\\"Log in\\")"'
            elif "sign up" in target_lower or "signup" in target_lower:
                return '"button:has-text(\\"Sign Up\\"), button:has-text(\\"Sign up\\")"'
            else:
                return '"button"'
        
        if "input" in target_lower or "field" in target_lower:
            # Determine input type
            if "username" in target_lower:
                return '"input[name*=\\"user\\"], input[id*=\\"user\\"], input[placeholder*=\\"user\\" i]"'
            elif "password" in target_lower:
                return '"input[type=\\"password\\"]"'
            elif "email" in target_lower:
                return '"input[type=\\"email\\"], input[name*=\\"email\\"], input[placeholder*=\\"email\\" i]"'
            elif "search" in target_lower:
                return '"input[type=\\"search\\"], input[placeholder*=\\"search\\" i]"'
            else:
                return '"input"'
        
        if "link" in target_lower:
            # Try to extract link text
            if "'" in target or '"' in target:
                import re
                text_match = re.search(r"['\"]([^'\"]+)['\"]", target)
                if text_match:
                    text = text_match.group(1)
                    return f'"a:has-text(\\"{text}\\")"'
            return '"a"'
        
        # Default: try text-based selector
        # Escape the target for use in selector
        escaped_target = target.replace('"', '\\"')
        return f'"text=\\"{escaped_target}\\""'


def generate_code(parsed_plan: Dict[str, Any]) -> str:
    """
    Convenience function to generate Playwright code
    
    Args:
        parsed_plan: Parsed test plan dictionary
        
    Returns:
        Generated Playwright Python code
    """
    generator = PlaywrightCodeGenerator()
    return generator.generate(parsed_plan)
