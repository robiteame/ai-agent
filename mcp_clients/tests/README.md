# Playwright Tests for MCP Clients

This directory contains Playwright tests for the MCP (Model Context Protocol) clients in the `mcp_clients` package.

## Prerequisites

Before running the tests, you need to install the required dependencies:

```bash
npm install -g playwright
playwright install
pip install playwright pytest pytest-asyncio
```

## Running Tests

### Run all tests
```bash
# From the mcp_clients/tests directory
npx playwright test
```

### Run tests with UI mode
```bash
npx playwright test --ui
```

### Run tests in a specific browser
```bash
npx playwright test --project=chromium
```

### Run tests in headed mode (with visible browser)
```bash
npx playwright test --headed
```

### Run only the frontend tests
```bash
npx playwright test test_mcp_frontend.py
```

## Test Structure

- `test_mcp_clients.py`: Contains core tests for the MCP client functionality
- `test_mcp_frontend.py`: Contains browser-based tests for MCP client interfaces
- `playwright.config.js`: Playwright configuration file
- `pytest.ini`: Pytest configuration file

## Test Categories

1. **AMap MCP Client Tests**: Test the AMap MCP client functionality, including:
   - Client initialization
   - Query processing
   - Route planning features

2. **Stdio MCP Client Tests**: Test the stdio MCP client functionality, including:
   - Client-server communication
   - Mathematical operations
   - Basic tool usage

3. **Frontend Integration Tests**: Test the browser interfaces for MCP clients, including:
   - Form interactions
   - Input validation
   - Response rendering

## Running Individual Test Files

You can run individual test files using:

```bash
python -m pytest tests/test_mcp_clients.py -v
python -m pytest tests/test_mcp_frontend.py -v
```

## Environment Variables

Some tests may require environment variables to be set, especially for API keys:

```bash
export AMAP_MCP_API="your-amap-api-key"
```

## Troubleshooting

- If tests fail due to missing browsers, run: `npx playwright install`
- If you encounter permission issues on Windows, run the command prompt as administrator
- For debugging, use the `--headed` flag to see the browser during test execution