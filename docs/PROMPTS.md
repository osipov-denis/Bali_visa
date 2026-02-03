# AI Prompt Library

**Purpose:** Reusable prompts for AI coding agents to ensure consistent, high-quality outputs
**Last Updated:** 2026-02-01

---

## Table of Contents

1. [Code Generation Prompts](#code-generation-prompts)
2. [Testing Prompts](#testing-prompts)
3. [Debugging Prompts](#debugging-prompts)
4. [Refactoring Prompts](#refactoring-prompts)
5. [Documentation Prompts](#documentation-prompts)
6. [Code Review Prompts](#code-review-prompts)

---

## Code Generation Prompts

### Add New Module

```
Create a new module src/{module_name}.py following the project's architecture patterns:

REQUIREMENTS:
- Use async/await for all I/O operations
- Add comprehensive docstrings (Google style)
- Include type hints for all function parameters and return values
- Use logging at INFO level for major operations, DEBUG for details
- Follow existing error handling patterns from auth.py
- Add unit tests in tests/test_{module_name}.py

ARCHITECTURE REFERENCE:
- See ARCHITECTURE.md for module structure
- See auth.py for async patterns
- See models.py for data model examples

CONTEXT:
{Provide specific details about what the module should do}

ACCEPTANCE CRITERIA:
- Module imports without errors
- All functions have type hints
- Logging configured properly
- Unit tests achieve 85%+ coverage
```

**Example Usage:**

```
Create a new module src/notification_manager.py following the project's architecture patterns:

CONTEXT:
- Send Telegram notifications when visa expires in < 15 days
- Send email notifications as backup
- Format messages with visa details (ID, expiry date, days remaining)
- Handle API failures gracefully (log and continue)
```

---

### Add New Function

```
Add a new function to {module_name}.py:

FUNCTION SIGNATURE:
async def {function_name}({parameters}) -> {return_type}:

PURPOSE:
{Describe what the function should do}

INPUTS:
- {param1}: {type} - {description}
- {param2}: {type} - {description}

OUTPUTS:
- Returns: {type} - {description}
- Raises: {exception_type} - {when}

REQUIREMENTS:
- Add comprehensive docstring with Args, Returns, Raises sections
- Include type hints
- Add logging (INFO for success, ERROR for failures)
- Handle edge cases: {list edge cases}
- Follow async/await patterns

TESTS:
Add tests for:
- Happy path (success case)
- Edge cases: {list}
- Error cases: {list}

REFERENCE:
See similar function: {existing_function_name} in {module}
```

**Example Usage:**

```
Add a new function to visa_checker.py:

FUNCTION SIGNATURE:
async def get_visa_by_id(visa_id: str) -> Optional[VisaRecord]:

PURPOSE:
Retrieve a specific visa record by its ID

INPUTS:
- visa_id: str - The visa ID to search for

OUTPUTS:
- Returns: Optional[VisaRecord] - The visa record if found, None otherwise
- Raises: ValueError - If visa_id is empty or invalid format

REQUIREMENTS:
- Search through all visa records in table
- Return first match (IDs should be unique)
- Handle case where visa_id not found (return None, don't raise)
- Log warning if no match found

TESTS:
- Test with valid visa_id (should return record)
- Test with non-existent ID (should return None)
- Test with empty string (should raise ValueError)

REFERENCE:
See similar function: get_latest_visa() in visa_checker.py
```

---

### Implement Data Model

```
Create a dataclass in src/models.py:

MODEL NAME: {ClassName}

FIELDS:
- {field1}: {type} - {description}
- {field2}: {type} - {description}

METHODS:
- __str__() - Human-readable string representation
- {custom_method}() - {description}

REQUIREMENTS:
- Use @dataclass decorator
- Add type hints for all fields
- Include docstring describing the model
- Add validation in __post_init__ if needed
- Implement __str__ for debugging

EXAMPLE USAGE:
```python
# Show how the model will be used
obj = {ClassName}(
    field1=value1,
    field2=value2
)
print(obj)  # Expected output
```

TESTS:
- Test creation with valid data
- Test validation (if applicable)
- Test __str__ output
```

**Example Usage:**

```
Create a dataclass in src/models.py:

MODEL NAME: NotificationPreferences

FIELDS:
- telegram_enabled: bool - Whether Telegram notifications are enabled
- email_enabled: bool - Whether email notifications are enabled
- threshold_days: int - Days before expiry to send notification (default: 15)
- quiet_hours_start: Optional[int] - Hour to start quiet period (0-23)
- quiet_hours_end: Optional[int] - Hour to end quiet period (0-23)

METHODS:
- is_notification_allowed(current_hour: int) -> bool - Check if notification allowed at this hour

REQUIREMENTS:
- Validate threshold_days > 0
- Validate quiet_hours in range 0-23 if provided
- At least one notification method must be enabled

TESTS:
- Test with telegram only
- Test with both enabled
- Test quiet hours logic
- Test invalid threshold (should raise ValueError)
```

---

## Testing Prompts

### Write Unit Tests

```
Create unit tests for {module}.py in tests/test_{module}.py:

TARGET COVERAGE: 85%+

TEST STRUCTURE:
- Use pytest framework
- Use pytest-asyncio for async tests
- Mock all external dependencies (Playwright, network calls)
- Use fixtures from tests/conftest.py

TESTS TO WRITE:
1. Happy path tests (success cases)
2. Edge case tests (boundary conditions, empty inputs)
3. Error case tests (invalid inputs, network failures)

MOCKING STRATEGY:
- Mock Playwright page interactions
- Mock external API calls
- Use sample data from tests/fixtures/

NAMING CONVENTION:
- test_{function_name}_{scenario}
  Example: test_login_success
           test_login_invalid_credentials
           test_login_timeout

ASSERTIONS:
- Use assert for conditions
- Use pytest.raises for exceptions
- Check both return values and side effects (logging, state changes)

REFERENCE:
See existing tests in tests/test_auth.py for patterns
```

**Example Usage:**

```
Create unit tests for visa_checker.py in tests/test_visa_checker.py:

MODULE: src/visa_checker.py
FUNCTIONS TO TEST:
- parse_visa_table()
- get_latest_visa()
- calculate_days_remaining()
- should_notify()

USE FIXTURES:
- SAMPLE_HTML_SINGLE_VISA
- SAMPLE_HTML_MULTIPLE_VISAS
- SAMPLE_HTML_EMPTY_TABLE

SPECIFIC TESTS:
1. parse_visa_table with single record
2. parse_visa_table with multiple records (verify sorting)
3. parse_visa_table with empty table (should return [])
4. get_latest_visa selects most recent arrival_date
5. calculate_days_remaining with future date (positive days)
6. calculate_days_remaining with past date (negative days)
7. should_notify returns True when days < threshold
8. should_notify returns False when days > threshold
```

---

### Write Integration Test

```
Create an integration test for the full workflow:

TEST NAME: test_{workflow_name}

WORKFLOW STEPS:
1. {Step 1}
2. {Step 2}
3. {Step 3}

PREREQUISITES:
- {Requirement 1}
- {Requirement 2}

SETUP:
- Use .env.test for credentials
- Initialize all required modules
- Set up test data

ASSERTIONS:
- After each step, verify expected state
- Check final outcome matches expectations
- Verify no errors in logs

CLEANUP:
- Close browser
- Clear test data
- Reset state

MARK AS INTEGRATION:
@pytest.mark.integration
```

**Example Usage:**

```
Create an integration test for the full workflow:

TEST NAME: test_full_visa_check_flow

WORKFLOW STEPS:
1. Login to e-Visa portal
2. Navigate to stay-permit page
3. Parse visa table
4. Get latest visa
5. Calculate days remaining
6. Navigate to extension page (if eligible)

PREREQUISITES:
- Valid test credentials in .env.test
- E-Visa portal accessible
- Test account has at least one visa record

ASSERTIONS:
- Login returns True
- Visa table contains at least one record
- Latest visa is selected correctly
- Days remaining calculated accurately
- Extension navigation successful (if status = TERBIT)

CLEANUP:
- Logout from portal
- Close browser
- Delete screenshots
```

---

## Debugging Prompts

### Analyze Error

```
Analyze this error and suggest fixes:

ERROR MESSAGE:
{Paste full error traceback}

CONTEXT:
- Module: src/{module}
- Function: {function}
- Expected behavior: {description}
- Actual behavior: {what happened}

STEPS TO REPRODUCE:
1. {Step 1}
2. {Step 2}
3. {Error occurs here}

ENVIRONMENT:
- Python version: {version}
- Relevant packages: {list}

PLEASE PROVIDE:
1. Root cause analysis (what caused the error?)
2. Immediate fix (how to resolve now?)
3. Prevention strategy (how to avoid in future?)
4. Test case to prevent regression
```

**Example Usage:**

```
Analyze this error and suggest fixes:

ERROR MESSAGE:
```
AttributeError: 'NoneType' object has no attribute 'inner_text'
  File "src/visa_checker.py", line 42, in parse_visa_table
    expired_date = await row.locator('td:nth-child(2)').inner_text()
```

CONTEXT:
- Module: src/visa_checker.py
- Function: parse_visa_table()
- Expected: Extract expired date from table cell
- Actual: Crashes when table row has no second cell

STEPS TO REPRODUCE:
1. Navigate to stay-permit page
2. Table has malformed row (missing cells)
3. parse_visa_table() called
4. Error occurs on row without expired_date cell
```

---

### Debug Selector Issues

```
Debug CSS selector that's not working:

SELECTOR: {css_selector}

TARGET ELEMENT:
{Describe what you're trying to select}

CURRENT BEHAVIOR:
- locator().count() returns: {number}
- Expected count: {number}

PAGE HTML SNIPPET:
{Paste relevant HTML structure}

PLEASE PROVIDE:
1. Analysis of why selector doesn't match
2. Corrected selector
3. Alternative selectors (more robust)
4. Suggestions for selector testing
```

**Example Usage:**

```
Debug CSS selector that's not working:

SELECTOR: 'table.visa-table tbody tr'

TARGET ELEMENT:
Rows in visa table on stay-permit page

CURRENT BEHAVIOR:
- locator().count() returns: 0
- Expected count: 2 (two visa records)

PAGE HTML SNIPPET:
<table class="table table-striped">
    <tbody>
        <tr><td>2025-12-15</td>...</tr>
        <tr><td>2024-01-01</td>...</tr>
    </tbody>
</table>

NOTE: Class name is "table table-striped", not "visa-table"
```

---

## Refactoring Prompts

### Extract Function

```
Refactor this code by extracting a function:

CODE TO REFACTOR:
```python
{Paste code block}
```

ISSUE:
- {Why refactoring is needed: duplication, complexity, etc.}

NEW FUNCTION SIGNATURE:
{Suggested signature, or ask AI to suggest}

REQUIREMENTS:
- Preserve existing functionality
- Add type hints and docstring
- Add unit tests for extracted function
- Update calling code to use new function
- Ensure no regression (existing tests still pass)
```

---

### Improve Error Handling

```
Improve error handling in this function:

CURRENT CODE:
```python
{Paste function}
```

ISSUES:
- {Issue 1: e.g., "Broad exception catch"}
- {Issue 2: e.g., "No logging"}
- {Issue 3: e.g., "Doesn't clean up resources"}

REQUIREMENTS:
- Catch specific exceptions
- Add logging for each error case
- Clean up resources (browser, files) in finally block
- Add retry logic for transient failures (if applicable)
- Provide helpful error messages to user

REFERENCE:
See error handling pattern in auth.py
```

---

## Documentation Prompts

### Generate Docstring

```
Generate a comprehensive docstring for this function:

FUNCTION:
```python
{Paste function signature and body}
```

STYLE: Google docstring format

INCLUDE:
- Brief one-line summary
- Detailed description (if complex)
- Args section (all parameters with types and descriptions)
- Returns section (type and description)
- Raises section (all exceptions that can be raised)
- Example usage (if helpful)

REQUIREMENTS:
- Use present tense ("Calculates", not "Calculate")
- Be specific about types (use actual type names)
- Describe edge cases in Args
- Include units for numeric values (e.g., "timeout in seconds")
```

---

### Update README

```
Update README.md with:

SECTION: {section_name}

CONTENT TO ADD:
{Describe what needs to be added}

STYLE REQUIREMENTS:
- Use clear headers and subheaders
- Include code examples for setup steps
- Add screenshots/diagrams where helpful (mention if needed)
- Use bullet points for lists
- Keep language simple and direct
- Include troubleshooting tips

TARGET AUDIENCE:
{e.g., "New users setting up for first time"}

REFERENCE:
See existing README sections for style
```

---

## Code Review Prompts

### Review Pull Request

```
Review this code change:

CHANGED FILES:
{List files}

CHANGES:
```python
{Paste diff or describe changes}
```

PURPOSE:
{What does this change accomplish?}

REVIEW CHECKLIST:
- [ ] Code follows project style (async/await, type hints, docstrings)
- [ ] Tests added for new functionality
- [ ] Error handling appropriate
- [ ] Logging at correct level
- [ ] No security issues (credentials, XSS, etc.)
- [ ] Performance considerations addressed
- [ ] Documentation updated (if needed)
- [ ] No breaking changes (or properly documented)

PROVIDE:
1. Overall assessment (approve/request changes)
2. Specific issues found (with line numbers)
3. Suggestions for improvement
4. Praise for good practices
```

---

### Security Review

```
Perform security review of this code:

CODE:
```python
{Paste code}
```

CHECK FOR:
- [ ] Credential exposure (in logs, error messages, print statements)
- [ ] SQL injection vulnerabilities (if database queries)
- [ ] XSS vulnerabilities (if HTML generation)
- [ ] Command injection (if shell commands)
- [ ] Path traversal (if file operations)
- [ ] Insecure randomness (if cryptography)
- [ ] Missing input validation
- [ ] Sensitive data in exceptions
- [ ] Hardcoded secrets

REPORT:
- Severity (Critical/High/Medium/Low)
- Description of vulnerability
- Exploit scenario
- Fix recommendation
- Prevention strategy
```

---

## Prompt Template Structure

**Good Prompt Anatomy:**

```
1. Clear objective
   "Create a function that..."

2. Specific requirements
   - Type hints required
   - Must handle edge case X
   - Performance: < 1 second

3. Context
   - Where it fits in architecture
   - Related functions
   - Constraints

4. Examples
   - Sample input/output
   - Usage examples

5. Acceptance criteria
   - How to verify it works
   - Test cases
   - Definition of done
```

---

## Prompt Best Practices

### DO ✅

- Be specific about requirements
- Provide examples and context
- Reference existing code for patterns
- Specify testing requirements
- Include error handling expectations
- Request documentation
- Define success criteria

### DON'T ❌

- Use vague terms ("make it better")
- Forget to specify type hints
- Ignore error handling
- Skip testing requirements
- Leave validation unspecified
- Assume AI knows project patterns

---

## Specialized Prompts

### Playwright Automation

```
Write Playwright automation for:

PAGE: {URL}

TASK:
{Describe what needs to be automated}

SELECTORS:
- {element1}: {selector}
- {element2}: {selector}

STEPS:
1. Navigate to {URL}
2. Wait for {element} to load
3. Click {element}
4. Fill {field} with {value}
5. Wait for {result}

ERROR HANDLING:
- Timeout: {action}
- Element not found: {action}
- Network error: {action}

VERIFICATION:
- How to verify success: {criteria}

REFERENCE:
See auth.py login() function for Playwright patterns
```

---

### Data Parsing

```
Parse this HTML/JSON structure:

SOURCE:
```html/json
{Paste sample data}
```

EXTRACT:
- {field1}: {location in structure}
- {field2}: {location in structure}

EDGE CASES:
- Missing fields: {how to handle}
- Invalid format: {how to handle}
- Empty structure: {how to handle}

OUTPUT FORMAT:
{Desired data structure (dict, list, dataclass)}

REQUIREMENTS:
- Use BeautifulSoup for HTML / json.loads for JSON
- Handle all edge cases gracefully
- Log warnings for unexpected structure
- Return None (or empty) if parsing fails

TESTS:
- Test with valid data
- Test with missing fields
- Test with malformed data
```

---

*Last Updated: 2026-02-01*

**How to Use This Library:**
1. Copy relevant prompt template
2. Fill in placeholders with project-specific details
3. Paste to AI coding agent
4. Review and iterate on output

**Contributing:**
When you create a helpful prompt, add it to this library for reuse!
