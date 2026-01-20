"""
Visa status checking module
"""
import logging
from datetime import datetime, timedelta


logger = logging.getLogger(__name__)


class VisaChecker:
    """Handles visa status checking"""

    def __init__(self, page, config):
        self.page = page
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.stay_permit_url = config.get('evisa', {}).get(
            'stay_permit_url', 
            'https://evisa.imigrasi.go.id/front/applications/stay-permit'
        )
        self.expiration_threshold = config.get('evisa', {}).get('expiration_threshold_days', 15)

    async def navigate_to_stay_permit(self):
        """Navigate to Stay Permit page via menu"""
        self.logger.info("Navigating to MY APPLICATION -> Stay Permit...")
        
        try:
            # Try to find and click MY APPLICATION menu
            menu_selectors = [
                'a:has-text("MY APPLICATION")',
                'a:has-text("My Application")',
                'button:has-text("MY APPLICATION")',
                '[data-menu="my-application"]',
            ]
            
            for selector in menu_selectors:
                try:
                    menu = await self.page.wait_for_selector(selector, timeout=5000)
                    if menu:
                        self.logger.info(f"Found menu: {selector}")
                        await menu.click()
                        await self.page.wait_for_timeout(2000)
                        break
                except:
                    continue
            
            # Try to find and click Stay Permit submenu
            stay_permit_selectors = [
                'a:has-text("Staypermit")',
                'a:has-text("Stay Permit")',
                'a:has-text("Stay permit")',
                'a[href*="stay-permit"]',
            ]
            
            for selector in stay_permit_selectors:
                try:
                    submenu = await self.page.wait_for_selector(selector, timeout=5000)
                    if submenu:
                        self.logger.info(f"Found submenu: {selector}")
                        await submenu.click()
                        await self.page.wait_for_timeout(3000)
                        return True
                except:
                    continue
            
            # Fallback: navigate directly to URL
            self.logger.info(f"Fallback: navigating directly to {self.stay_permit_url}")
            await self.page.goto(self.stay_permit_url, wait_until="domcontentloaded", timeout=60000)
            await self.page.wait_for_timeout(3000)
            return True
            
        except Exception as e:
            self.logger.error(f"Error navigating to Stay Permit: {e}")
            return False

    async def get_visa_records(self):
        """
        Get all visa records from the Stay Permit table
        
        Returns:
            list: List of visa records with parsed dates
        """
        self.logger.info("Extracting visa records from table...")
        
        records = []
        
        try:
            # Wait for table to load
            table_selectors = [
                'table',
                '.table',
                '[class*="table"]',
                'tbody',
            ]
            
            table = None
            for selector in table_selectors:
                try:
                    table = await self.page.wait_for_selector(selector, timeout=10000)
                    if table:
                        self.logger.info(f"Found table: {selector}")
                        break
                except:
                    continue
            
            if not table:
                self.logger.warning("Could not find visa records table")
                return []
            
            # Get all rows
            rows = await self.page.query_selector_all('tbody tr')
            self.logger.info(f"Found {len(rows)} rows in table")
            
            for i, row in enumerate(rows):
                try:
                    cells = await row.query_selector_all('td')
                    if len(cells) < 5:
                        continue
                    
                    # Extract cell text
                    cell_texts = []
                    for cell in cells:
                        text = await cell.inner_text()
                        cell_texts.append(text.strip())
                    
                    self.logger.debug(f"Row {i}: {cell_texts}")
                    
                    record = {
                        'row_index': i,
                        'raw_cells': cell_texts,
                        'arrival_date': None,
                        'expired_date': None,
                        'status': None,
                        'row_element': row
                    }
                    
                    # Try to find dates in cells
                    for j, text in enumerate(cell_texts):
                        date = self._parse_date(text)
                        if date:
                            if record['arrival_date'] is None:
                                record['arrival_date'] = date
                                record['arrival_date_str'] = text
                            elif record['expired_date'] is None:
                                record['expired_date'] = date
                                record['expired_date_str'] = text
                        
                        if 'TERBIT' in text.upper():
                            record['status'] = 'TERBIT'
                    
                    if record['arrival_date'] and record['expired_date']:
                        records.append(record)
                        self.logger.info(f"Parsed record: Arrival={record['arrival_date_str']}, Expired={record['expired_date_str']}, Status={record['status']}")
                
                except Exception as e:
                    self.logger.warning(f"Error parsing row {i}: {e}")
                    continue
            
            return records
            
        except Exception as e:
            self.logger.error(f"Error getting visa records: {e}")
            return []

    def _parse_date(self, text):
        """Try to parse a date string in various formats"""
        formats = [
            '%d-%m-%Y',
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%Y/%m/%d',
            '%d %b %Y',
            '%d %B %Y',
        ]
        
        text = text.strip()
        
        for fmt in formats:
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        
        return None

    async def check_visa_status(self):
        """
        Check visa expiration status with retry logic
        
        Returns:
            dict: Visa status information with recommendation
        """
        self.logger.info("=" * 60)
        self.logger.info("CHECKING VISA STATUS")
        self.logger.info("=" * 60)
        
        result = {
            'success': False,
            'message': '',
            'days_until_expiration': None,
            'expired_date': None,
            'needs_extension': False,
            'latest_record': None
        }
        
        try:
            # Navigate to Stay Permit page
            if not await self.navigate_to_stay_permit():
                result['message'] = "Failed to navigate to Stay Permit page"
                return result
            
            # Retry logic with increasing delays: 10s, 30s, 60s
            retry_delays = [10, 30, 60]
            records = []
            
            for attempt, delay in enumerate(retry_delays, 1):
                self.logger.info(f"Attempt {attempt}/{len(retry_delays)}: Waiting {delay} seconds for data to load...")
                await self.page.wait_for_timeout(delay * 1000)
                
                records = await self.get_visa_records()
                
                if records:
                    self.logger.info(f"Found {len(records)} visa records on attempt {attempt}")
                    break
                else:
                    if attempt < len(retry_delays):
                        self.logger.warning(f"No records found yet. Will retry in {retry_delays[attempt]} seconds...")
                    else:
                        self.logger.error("No records found after all retry attempts")
            
            if not records:
                result['message'] = "No visa records found after waiting 10s + 30s + 60s"
                self.logger.error("=" * 60)
                self.logger.error("FAILED: No visa records found in the table")
                self.logger.error("Total wait time: 100 seconds")
                self.logger.error("=" * 60)
                return result
            
            # Sort by arrival date (descending) to get the latest
            records.sort(key=lambda x: x['arrival_date'], reverse=True)
            latest = records[0]
            
            self.logger.info(f"Latest visa record: Arrival={latest['arrival_date_str']}, Expired={latest['expired_date_str']}")
            
            # Calculate days until expiration
            today = datetime.now()
            days_remaining = (latest['expired_date'] - today).days
            
            result['success'] = True
            result['days_until_expiration'] = days_remaining
            result['expired_date'] = latest['expired_date_str']
            result['latest_record'] = latest
            
            # Check if extension is needed
            if days_remaining < self.expiration_threshold:
                result['needs_extension'] = True
                result['message'] = f"VISA EXTENSION NEEDED! Expires in {days_remaining} days (on {latest['expired_date_str']})"
                self.logger.warning("=" * 60)
                self.logger.warning(f"WARNING: Visa expires in {days_remaining} days!")
                self.logger.warning(f"Expired Date: {latest['expired_date_str']}")
                self.logger.warning(f"Threshold: {self.expiration_threshold} days")
                self.logger.warning("RECOMMENDATION: Extend your visa now!")
                self.logger.warning("=" * 60)
            else:
                result['message'] = f"Visa is valid. Expires in {days_remaining} days (on {latest['expired_date_str']})"
                self.logger.info("=" * 60)
                self.logger.info(f"Visa is VALID")
                self.logger.info(f"Days remaining: {days_remaining}")
                self.logger.info(f"Expired Date: {latest['expired_date_str']}")
                self.logger.info("=" * 60)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error checking visa status: {e}")
            result['message'] = f"Error: {e}"
            return result
