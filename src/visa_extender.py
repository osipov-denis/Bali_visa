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

    async def extend_visa(self, visa_record):
        """
        Initiate visa extension process
        
        Args:
            visa_record: Dictionary with visa record data
            
        Returns:
            dict: Result of extension initiation
        """
        self.logger.info("=" * 60)
        self.logger.info("STARTING VISA EXTENSION PROCESS")
        self.logger.info("=" * 60)
        
        result = {
            'success': False,
            'message': '',
            'product_selection_url': None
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
            row = visa_record.get('row_element')
            
            # Try to find and click EXTEND
            extend_clicked = False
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
                        extend_clicked = True
                        break
                except:
                    continue
            
            if not extend_clicked:
                result['message'] = "Failed to click EXTEND button"
                self.logger.error(result['message'])
                return result
            
            # Step 3: Wait for product-selection page
            self.logger.info("Waiting for product-selection page...")
            await self.page.wait_for_timeout(5000)
            
            current_url = self.page.url
            self.logger.info(f"Current URL: {current_url}")
            
            if "product-selection" in current_url:
                result['success'] = True
                result['product_selection_url'] = current_url
                result['message'] = "Successfully navigated to product-selection page"
                
                self.logger.info("=" * 60)
                self.logger.info("SUCCESS: Reached product-selection page!")
                self.logger.info(f"URL: {current_url}")
                self.logger.info("=" * 60)
                self.logger.info("STOPPING HERE as per PRD requirements")
                self.logger.info("=" * 60)
            else:
                result['message'] = f"Did not reach product-selection page. Current URL: {current_url}"
                self.logger.warning(result['message'])
            
            return result
            
        except Exception as e:
            result['message'] = f"Error during visa extension: {e}"
            self.logger.error(result['message'])
            return result
