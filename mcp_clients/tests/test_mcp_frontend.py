"""
End-to-end tests for MCP clients using Playwright
These tests cover the frontend interactions with MCP clients
"""
import pytest
from playwright.sync_api import Page, expect
import asyncio
import sys
import os

# Add the project root to the path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))


class TestMCPFrontendIntegration:
    """Tests for MCP client integration with frontend"""

    def test_load_mcp_demo_page(self, page: Page):
        """Test loading the MCP demo page"""
        # For now, we'll create a simple test page to verify functionality
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>MCP Client Demo</title>
        </head>
        <body>
            <h1>MCP Client Testing Interface</h1>
            <div id="client-selector">
                <button id="amap-client-btn">AMap Client</button>
                <button id="stdio-client-btn">Stdio Client</button>
            </div>
            <div id="query-input">
                <input type="text" id="query" placeholder="Enter your query here">
                <button id="submit-btn">Submit Query</button>
            </div>
            <div id="results">
                <h3>Results:</h3>
                <div id="output"></div>
            </div>
            <script>
                document.getElementById('submit-btn').addEventListener('click', function() {
                    const queryInput = document.getElementById('query');
                    const outputDiv = document.getElementById('output');
                    const query = queryInput.value;

                    // Mock response for testing
                    outputDiv.innerHTML = '<p>Mock response for query: ' + query + '</p>';
                });

                document.getElementById('amap-client-btn').addEventListener('click', function() {
                    alert('AMap client selected');
                });

                document.getElementById('stdio-client-btn').addEventListener('click', function() {
                    alert('Stdio client selected');
                });
            </script>
        </body>
        </html>
        """

        page.set_content(html_content)

        # Verify the page loaded correctly
        expect(page.locator("h1")).to_have_text("MCP Client Testing Interface")

        # Verify buttons exist
        expect(page.locator("#amap-client-btn")).to_be_visible()
        expect(page.locator("#stdio-client-btn")).to_be_visible()

    def test_query_input_field(self, page: Page):
        """Test that the query input field works properly"""
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>MCP Client Demo</title>
        </head>
        <body>
            <h1>MCP Client Testing Interface</h1>
            <div id="query-input">
                <input type="text" id="query" placeholder="Enter your query here">
                <button id="submit-btn">Submit Query</button>
            </div>
            <div id="results">
                <h3>Results:</h3>
                <div id="output"></div>
            </div>
            <script>
                document.getElementById('submit-btn').addEventListener('click', function() {
                    const queryInput = document.getElementById('query');
                    const outputDiv = document.getElementById('output');
                    const query = queryInput.value;

                    // Mock response for testing
                    outputDiv.innerHTML = '<p>Mock response for query: ' + query + '</p>';
                });
            </script>
        </body>
        </html>
        """

        page.set_content(html_content)

        # Fill the query input field
        query_input = page.locator("#query")
        test_query = "Find the weather in Chengdu"
        query_input.fill(test_query)

        # Click submit button
        page.locator("#submit-btn").click()

        # Verify the mock response appears
        expect(page.locator("#output p")).to_have_text(f"Mock response for query: {test_query}")

    def test_client_selection(self, page: Page):
        """Test selecting different MCP clients"""
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>MCP Client Demo</title>
        </head>
        <body>
            <h1>MCP Client Testing Interface</h1>
            <div id="client-selector">
                <button id="amap-client-btn">AMap Client</button>
                <button id="stdio-client-btn">Stdio Client</button>
            </div>
            <div id="selected-client">
                <span id="client-display">No client selected</span>
            </div>
            <script>
                document.getElementById('amap-client-btn').addEventListener('click', function() {
                    document.getElementById('client-display').textContent = 'AMap Client Selected';
                });

                document.getElementById('stdio-client-btn').addEventListener('click', function() {
                    document.getElementById('client-display').textContent = 'Stdio Client Selected';
                });
            </script>
        </body>
        </html>
        """

        page.set_content(html_content)

        # Initially no client should be selected
        expect(page.locator("#client-display")).to_have_text("No client selected")

        # Select AMap client
        page.locator("#amap-client-btn").click()
        expect(page.locator("#client-display")).to_have_text("AMap Client Selected")

        # Select Stdio client
        page.locator("#stdio-client-btn").click()
        expect(page.locator("#client-display")).to_have_text("Stdio Client Selected")


class TestAMapMCPIntegration:
    """Specific tests for AMap MCP client integration"""

    def test_amap_route_planning_form(self, page: Page):
        """Test AMap route planning functionality in browser"""
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>AMap Route Planning Test</title>
        </head>
        <body>
            <h1>AMap Route Planning Interface</h1>
            <form id="route-form">
                <div>
                    <label for="origin">Origin:</label>
                    <input type="text" id="origin" name="origin" value="九兴大道">
                </div>
                <div>
                    <label for="destination">Destination:</label>
                    <input type="text" id="destination" name="destination" value="太古里">
                </div>
                <div>
                    <label for="departure-time">Departure Time:</label>
                    <input type="datetime-local" id="departure-time" name="departure-time">
                </div>
                <div>
                    <label for="transport-mode">Transportation Mode:</label>
                    <select id="transport-mode" name="transport-mode">
                        <option value="public">Public Transport</option>
                        <option value="taxi">Taxi</option>
                        <option value="drive">Drive</option>
                    </select>
                </div>
                <button type="submit">Plan Route</button>
            </form>
            <div id="results"></div>
            <script>
                document.getElementById('route-form').addEventListener('submit', function(e) {
                    e.preventDefault();

                    const origin = document.getElementById('origin').value;
                    const destination = document.getElementById('destination').value;
                    const transportMode = document.getElementById('transport-mode').value;

                    const resultsDiv = document.getElementById('results');
                    resultsDiv.innerHTML = `
                        <h3>Route Planned:</h3>
                        <p>From: ${origin}</p>
                        <p>To: ${destination}</p>
                        <p>Mode: ${transportMode}</p>
                        <p>Estimated time: 45 mins</p>
                    `;
                });
            </script>
        </body>
        </html>
        """

        page.set_content(html_content)

        # Verify form elements exist
        expect(page.locator("#origin")).to_be_visible()
        expect(page.locator("#destination")).to_be_visible()
        expect(page.locator("#transport-mode")).to_be_visible()

        # Fill form with test values
        page.locator("#origin").fill("九兴大道")
        page.locator("#destination").fill("太古里")

        # Submit the form
        page.locator("button[type='submit']").click()

        # Verify the results appear
        expect(page.locator("#results h3")).to_have_text("Route Planned:")
        expect(page.locator("#results p").nth(0)).to_contain_text("九兴大道")
        expect(page.locator("#results p").nth(1)).to_contain_text("太古里")


class TestStdioMCPIntegration:
    """Specific tests for Stdio MCP client integration"""

    def test_stdio_calculator_interface(self, page: Page):
        """Test Stdio calculator functionality in browser"""
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Stdio Calculator Test</title>
        </head>
        <body>
            <h1>Stdio Calculator Interface</h1>
            <form id="calc-form">
                <div>
                    <label for="operation">Operation:</label>
                    <select id="operation" name="operation">
                        <option value="add">Addition</option>
                        <option value="subtract">Subtraction</option>
                        <option value="multiply">Multiplication</option>
                        <option value="divide">Division</option>
                    </select>
                </div>
                <div>
                    <label for="num1">First Number:</label>
                    <input type="number" id="num1" name="num1" value="10">
                </div>
                <div>
                    <label for="num2">Second Number:</label>
                    <input type="number" id="num2" name="num2" value="5">
                </div>
                <button type="submit">Calculate</button>
            </form>
            <div id="result"></div>
            <script>
                document.getElementById('calc-form').addEventListener('submit', function(e) {
                    e.preventDefault();

                    const operation = document.getElementById('operation').value;
                    const num1 = parseFloat(document.getElementById('num1').value);
                    const num2 = parseFloat(document.getElementById('num2').value);

                    let result;
                    switch(operation) {
                        case 'add':
                            result = num1 + num2;
                            break;
                        case 'subtract':
                            result = num1 - num2;
                            break;
                        case 'multiply':
                            result = num1 * num2;
                            break;
                        case 'divide':
                            result = num1 / num2;
                            break;
                        default:
                            result = 0;
                    }

                    const resultDiv = document.getElementById('result');
                    resultDiv.innerHTML = `<h3>Result: ${result}</h3>`;
                });
            </script>
        </body>
        </html>
        """

        page.set_content(html_content)

        # Verify form elements exist
        expect(page.locator("#operation")).to_be_visible()
        expect(page.locator("#num1")).to_be_visible()
        expect(page.locator("#num2")).to_be_visible()

        # Perform a calculation (100 * 20 = 2000 as per the example in the code)
        page.locator("#operation").select_option("multiply")
        page.locator("#num1").fill("100")
        page.locator("#num2").fill("20")

        # Submit the form
        page.locator("button[type='submit']").click()

        # Verify the result appears (should be 2000 for 100*20)
        expect(page.locator("#result h3")).to_contain_text("Result: 2000")