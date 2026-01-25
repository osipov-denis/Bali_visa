"""
Visa extension module
"""
import logging


logger = logging.getLogger(__name__)


class VisaExtender:
    """Handles visa extension process"""

    def __init__(self, page, config):
        """
        Initialize visa extender

        Args:
            page: Playwright page object
            config: Application configuration
        """
        self.page = page
        self.config = config
        self.logger = logging.getLogger(__name__)

    async def check_extend_availability(self, visa_record):
        """
        Check if EXTEND action is available for the visa record
        
        Args:
            visa_record: Dictionary with visa record data including row_element
            
        Returns:
            dict: Status and extend URL if available
        """
        self.logger.info("Checking EXTEND availability...")
        
        result = {
            'can_extend': False,
            'status': None,
            'extend_url': None,
            'message': ''
        }
        
        try:
            # Check status is TERBIT
            if visa_record.get('status') != 'TERBIT':
                result['message'] = f"Cannot extend: Status is '{visa_record.get('status')}', must be 'TERBIT'"
                self.logger.warning(result['message'])
                return result
            
            result['status'] = 'TERBIT'
            self.logger.info("Status is TERBIT - checking for EXTEND action...")
            
            # Find Action dropdown/button in the row
            row = visa_record.get('row_element')
            if not row:
                result['message'] = "No row element available"
                return result
            
            # Look for Action dropdown or EXTEND link
            extend_selectors = [
                'a:has-text("EXTEND")',
                'button:has-text("EXTEND")',
                'a:has-text("Extend")',
                'select option:has-text("EXTEND")',
                '[data-action="extend"]',
            ]
            
            # First try to find dropdown and click it
            dropdown_selectors = [
                'select',
                '.dropdown',
                'button.dropdown-toggle',
                '[data-toggle="dropdown"]',
                '.action-dropdown',
            ]
            
            # Try to open dropdown first
            for selector in dropdown_selectors:
                try:
                    dropdown = await row.query_selector(selector)
                    if dropdown:
                        self.logger.info(f"Found dropdown: {selector}")
                        await dropdown.click()
                        await self.page.wait_for_timeout(1000)
                        break
                except:
                    continue
            
            # Now look for EXTEND link/option
            extend_link = None
            for selector in extend_selectors:
                try:
                    # Try in the row first
                    extend_link = await row.query_selector(selector)
                    if extend_link:
                        self.logger.info(f"Found EXTEND in row: {selector}")
                        break
                except:
                    continue
                
                try:
                    # Try in the whole page (for dropdown menus that appear outside row)
                    extend_link = await self.page.wait_for_selector(selector, timeout=2000)
                    if extend_link:
                        self.logger.info(f"Found EXTEND in page: {selector}")
                        break
                except:
                    continue
            
            if extend_link:
                result['can_extend'] = True
                result['message'] = "EXTEND action is available"
                self.logger.info("EXTEND action found and available!")
                
                # Try to get the URL
                try:
                    href = await extend_link.get_attribute('href')
                    if href:
                        result['extend_url'] = href
                        self.logger.info(f"EXTEND URL: {href}")
                except:
                    pass
            else:
                result['message'] = "EXTEND action not found in the Action menu"
                self.logger.warning(result['message'])
            
            return result
            
        except Exception as e:
            result['message'] = f"Error checking extend availability: {e}"
            self.logger.error(result['message'])
            return result

    async def extend_visa(self, visa_record, passport_data=None, ticket_file_path=None):
        """
        Complete visa extension process with form filling and document upload

        Args:
            visa_record: Dictionary with visa record data
            passport_data: Optional dict with saved passport data from DB (for form pre-filling)
            ticket_file_path: Path to new outbound ticket file (required for extension)

        Returns:
            dict: Result of extension process with payment URL and new expiry date
        """
        self.logger.info("=" * 60)
        self.logger.info("STARTING VISA EXTENSION PROCESS")
        self.logger.info("=" * 60)

        result = {
            'success': False,
            'message': '',
            'payment_url': None,
            'application_id': None,
            'new_expiry_date': None
        }

        try:
            # Step 1: Check if extension is available
            availability = await self.check_extend_availability(visa_record)

            if not availability['can_extend']:
                result['message'] = availability['message']
                self.logger.error(f"Cannot extend visa: {result['message']}")
                return result

            self.logger.info("EXTEND action is available, proceeding...")

            # Step 2: Click EXTEND
            if not await self._click_extend_button(visa_record):
                result['message'] = "Failed to click EXTEND button"
                self.logger.error(result['message'])
                return result

            # Step 3: Wait for product-selection page
            self.logger.info("Waiting for product-selection page...")
            await self.page.wait_for_timeout(5000)

            current_url = self.page.url
            self.logger.info(f"Current URL: {current_url}")

            if "product-selection" not in current_url:
                result['message'] = f"Did not reach product-selection page. Current URL: {current_url}"
                self.logger.warning(result['message'])
                return result

            self.logger.info("SUCCESS: Reached product-selection page!")

            # Step 4: Select extension product (B211A - 30 days extension)
            if not await self._select_extension_product():
                result['message'] = "Failed to select extension product"
                self.logger.error(result['message'])
                return result

            # Step 5: Fill application form with saved passport data
            if passport_data:
                if not await self._fill_extension_form(passport_data):
                    result['message'] = "Failed to fill extension form"
                    self.logger.error(result['message'])
                    return result
            else:
                self.logger.warning("No passport data provided - form may need manual filling")

            # Step 6: Upload new outbound ticket
            if ticket_file_path:
                if not await self._upload_ticket(ticket_file_path):
                    result['message'] = "Failed to upload ticket"
                    self.logger.error(result['message'])
                    return result
            else:
                self.logger.warning("No ticket file provided - upload may need manual completion")

            # Step 7: Submit extension request
            if not await self._submit_extension():
                result['message'] = "Failed to submit extension"
                self.logger.error(result['message'])
                return result

            # Step 8: Wait for payment page
            await self.page.wait_for_timeout(10000)
            current_url = self.page.url

            if "payment" in current_url.lower() or "invoice" in current_url.lower():
                self.logger.info("Extension submitted successfully - redirected to payment")

                # Extract payment URL
                result['payment_url'] = current_url

                # Extract application ID
                result['application_id'] = await self._extract_application_id()

                # Extract new expiry date from confirmation page
                result['new_expiry_date'] = await self._extract_new_expiry_date()

                result['success'] = True
                result['message'] = "Visa extension submitted successfully"

                self.logger.info("=" * 60)
                self.logger.info("EXTENSION SUCCESS!")
                self.logger.info(f"Payment URL: {result['payment_url']}")
                self.logger.info(f"Application ID: {result['application_id']}")
                self.logger.info(f"New Expiry Date: {result['new_expiry_date']}")
                self.logger.info("=" * 60)
            else:
                result['message'] = f"Extension submission failed - unexpected URL: {current_url}"
                self.logger.error(result['message'])

            return result

        except Exception as e:
            result['message'] = f"Error during visa extension: {e}"
            self.logger.error(result['message'], exc_info=True)
            return result

    async def _click_extend_button(self, visa_record):
        """Click EXTEND button in visa table"""
        try:
            row = visa_record.get('row_element')

            # Try to find and click EXTEND
            extend_selectors = [
                'a:has-text("EXTEND")',
                'button:has-text("EXTEND")',
                'a:has-text("Extend")',
            ]

            # First try dropdown
            dropdown_selectors = [
                'select',
                '.dropdown',
                'button.dropdown-toggle',
            ]

            for selector in dropdown_selectors:
                try:
                    dropdown = await row.query_selector(selector)
                    if dropdown:
                        await dropdown.click()
                        await self.page.wait_for_timeout(1000)
                        break
                except:
                    continue

            # Click EXTEND
            for selector in extend_selectors:
                try:
                    extend_link = await row.query_selector(selector)
                    if not extend_link:
                        extend_link = await self.page.wait_for_selector(selector, timeout=2000)

                    if extend_link:
                        self.logger.info(f"Clicking EXTEND: {selector}")
                        await extend_link.click()
                        return True
                except:
                    continue

            return False
        except Exception as e:
            self.logger.error(f"Error clicking EXTEND button: {e}")
            return False

    async def _select_extension_product(self):
        """Select B211A extension product (30 days)"""
        try:
            self.logger.info("Selecting extension product...")

            # Wait for product options to load
            await self.page.wait_for_timeout(3000)

            # Try different selectors for B211A extension
            product_selectors = [
                'button:has-text("B211A")',
                'a:has-text("B211A")',
                'div:has-text("B211A Extension")',
                'label:has-text("30 days")',
                'input[value="B211A"]',
                '[data-product="B211A"]',
            ]

            for selector in product_selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        self.logger.info(f"Found B211A product: {selector}")
                        await element.click()
                        await self.page.wait_for_timeout(2000)
                        return True
                except:
                    continue

            # If specific B211A selector fails, try first extension option
            generic_selectors = [
                'button[data-action="select-product"]:first-child',
                '.product-card:first-child button',
                'input[name="product"]:first-child',
            ]

            for selector in generic_selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        self.logger.info(f"Selecting first product option: {selector}")
                        await element.click()
                        await self.page.wait_for_timeout(2000)
                        return True
                except:
                    continue

            self.logger.warning("Could not find extension product selector")
            return False

        except Exception as e:
            self.logger.error(f"Error selecting extension product: {e}")
            return False

    async def _fill_extension_form(self, passport_data):
        """Fill extension form with saved passport data"""
        try:
            self.logger.info("Filling extension form with saved data...")

            # Wait for form to load
            await self.page.wait_for_timeout(3000)

            # Field mapping (passport_data keys -> form field selectors)
            field_mapping = {
                "passport_number": 'input[name="passport_number"]',
                "full_name": 'input[name="full_name"]',
                "surname": 'input[name="surname"]',
                "given_names": 'input[name="given_names"]',
                "nationality": 'select[name="nationality"]',
                "place_of_birth": 'input[name="place_of_birth"]',
                "date_of_birth": 'input[name="date_of_birth"]',
            }

            filled_count = 0

            for field, selector in field_mapping.items():
                if field in passport_data and passport_data[field]:
                    try:
                        element = await self.page.wait_for_selector(selector, timeout=5000)
                        if element:
                            value = str(passport_data[field])

                            # Handle different field types
                            if field == "nationality":
                                # Select dropdown
                                await self.page.select_option(selector, value=value)
                            elif "date" in field:
                                # Date field - format as YYYY-MM-DD
                                if hasattr(passport_data[field], 'strftime'):
                                    value = passport_data[field].strftime('%Y-%m-%d')
                                await element.fill(value)
                            else:
                                # Text input
                                await element.fill(value)

                            filled_count += 1
                            self.logger.info(f"Filled {field}: {value}")
                    except Exception as e:
                        self.logger.warning(f"Could not fill {field}: {e}")

            self.logger.info(f"Filled {filled_count} form fields")
            return filled_count > 0

        except Exception as e:
            self.logger.error(f"Error filling extension form: {e}")
            return False

    async def _upload_ticket(self, ticket_file_path):
        """Upload new outbound ticket"""
        try:
            self.logger.info(f"Uploading ticket: {ticket_file_path}")

            # Wait for upload section
            await self.page.wait_for_timeout(2000)

            # Try different selectors for ticket upload
            upload_selectors = [
                'input[type="file"][name*="ticket"]',
                'input[type="file"][name*="flight"]',
                'input[type="file"][accept*="pdf"]',
                'input[type="file"]',
            ]

            for selector in upload_selectors:
                try:
                    upload_input = await self.page.wait_for_selector(selector, timeout=5000)
                    if upload_input:
                        self.logger.info(f"Found upload input: {selector}")
                        await upload_input.set_input_files(ticket_file_path)
                        await self.page.wait_for_timeout(3000)
                        self.logger.info("Ticket uploaded successfully")
                        return True
                except:
                    continue

            self.logger.warning("Could not find ticket upload input")
            return False

        except Exception as e:
            self.logger.error(f"Error uploading ticket: {e}")
            return False

    async def _submit_extension(self):
        """Submit extension request"""
        try:
            self.logger.info("Submitting extension request...")

            # Wait before submission
            await self.page.wait_for_timeout(2000)

            # Try different submit button selectors
            submit_selectors = [
                'button[type="submit"]',
                'button:has-text("Submit")',
                'button:has-text("Proceed")',
                'button:has-text("Continue")',
                'input[type="submit"]',
                'button.btn-primary',
            ]

            for selector in submit_selectors:
                try:
                    submit_button = await self.page.wait_for_selector(selector, timeout=5000)
                    if submit_button:
                        self.logger.info(f"Found submit button: {selector}")
                        await submit_button.click()
                        self.logger.info("Clicked submit button")
                        return True
                except:
                    continue

            self.logger.warning("Could not find submit button")
            return False

        except Exception as e:
            self.logger.error(f"Error submitting extension: {e}")
            return False

    async def _extract_application_id(self):
        """Extract application ID from payment/confirmation page"""
        try:
            # Try different selectors for application ID
            id_selectors = [
                '[data-application-id]',
                '.application-id',
                '#application-id',
                'span:has-text("Application ID")',
                'div:has-text("Reference")',
            ]

            for selector in id_selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        text = await element.inner_text()
                        # Extract ID from text (usually format: "Application ID: ABC123")
                        import re
                        match = re.search(r'[A-Z0-9]{6,}', text)
                        if match:
                            app_id = match.group(0)
                            self.logger.info(f"Extracted application ID: {app_id}")
                            return app_id
                except:
                    continue

            # Try to extract from URL
            current_url = self.page.url
            import re
            match = re.search(r'application[/_-]([A-Z0-9]+)', current_url, re.IGNORECASE)
            if match:
                app_id = match.group(1)
                self.logger.info(f"Extracted application ID from URL: {app_id}")
                return app_id

            self.logger.warning("Could not extract application ID")
            return None

        except Exception as e:
            self.logger.error(f"Error extracting application ID: {e}")
            return None

    async def _extract_new_expiry_date(self):
        """Extract new expiry date from confirmation page"""
        try:
            # Try different selectors for expiry date
            date_selectors = [
                '[data-expiry-date]',
                '.expiry-date',
                'span:has-text("Expiry")',
                'span:has-text("Valid Until")',
                'td:has-text("Expiry Date")',
            ]

            for selector in date_selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        text = await element.inner_text()
                        # Extract date from text
                        import re
                        # Match various date formats: DD/MM/YYYY, YYYY-MM-DD, DD-MM-YYYY
                        date_patterns = [
                            r'\d{4}-\d{2}-\d{2}',
                            r'\d{2}/\d{2}/\d{4}',
                            r'\d{2}-\d{2}-\d{4}',
                        ]
                        for pattern in date_patterns:
                            match = re.search(pattern, text)
                            if match:
                                expiry_date = match.group(0)
                                self.logger.info(f"Extracted expiry date: {expiry_date}")
                                return expiry_date
                except:
                    continue

            self.logger.warning("Could not extract expiry date")
            return None

        except Exception as e:
            self.logger.error(f"Error extracting expiry date: {e}")
            return None
