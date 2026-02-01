import logging
import time
import random
import os
import sys
from dotenv import load_dotenv
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException

# Import configuration
import config

# Load environment variables from .env file
load_dotenv()

# Setup logging with the requested format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("linkedin_bot.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class LinkedinBot:
    """
    Automates applying to 'Easy Apply' jobs on LinkedIn using undetected_chromedriver.
    """

    def __init__(self):
        """
        Initialize the bot, load environment variables and configuration.
        """
        logger.info("Initializing LinkedinBot...")
        self.email = os.getenv("LINKEDIN_EMAIL")
        self.password = os.getenv("LINKEDIN_PASSWORD")
        self.answers = config.ANSWER_KEY
        self.search_url = config.JOB_SEARCH_URL
        self.driver = None

        if not self.email or not self.password:
            logger.error("Credentials not found. Please set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env file.")
            sys.exit(1)

    def setup_driver(self):
        """
        Initializes the undetected_chromedriver with specific options to avoid detection.
        Uses a persistent user data directory to maintain login sessions.
        """
        logger.info("Setting up Chrome driver...")
        options = uc.ChromeOptions()
        
        # Use a persistent profile to save login state (cookies, local storage)
        # This avoids needing to log in (and solve 2FA) every time
        profile_path = os.path.join(os.getcwd(), 'linkedin_profile')
        options.add_argument(f"--user-data-dir={profile_path}")
        
        # Maximize to ensure all elements are visible
        options.add_argument("--start-maximized")
        
        try:
            # Force version 144 to match installed Chrome
            self.driver = uc.Chrome(options=options, version_main=144)
            logger.info("Driver setup complete.")
        except Exception as e:
            logger.critical(f"Failed to setup driver: {e}")
            sys.exit(1)

    def login(self):
        """
        Handles the login process.
        Checks if already logged in by looking for the feed.
        If not, attempts to log in using credentials.
        """
        logger.info("Checking login status...")
        try:
            self.driver.get("https://www.linkedin.com/feed/")
            
            # Check for a common element present when logged in (e.g., the global nav bar)
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "global-nav"))
                )
                logger.info("Already logged in.")
                return
            except TimeoutException:
                logger.info("Not logged in. Navigating to login page...")

            # If not logged in, go to login page
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for email field
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )

            # Enter credentials
            self.driver.find_element(By.ID, "username").send_keys(self.email)
            time.sleep(random.uniform(1, 2))
            self.driver.find_element(By.ID, "password").send_keys(self.password)
            time.sleep(random.uniform(1, 2))
            
            # Click sign in
            self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            
            # Wait for post-login redirect (user manually handles CAPTCHA if it appears the very first time)
            logger.info("Logged in. Waiting 15-30 seconds for manual verification/loading...")
            time.sleep(random.uniform(15, 30))
            
        except Exception as e:
            logger.error(f"Error during login: {e}")
            raise

    def job_search(self):
        """
        Navigates to the defined job search URL and waits for results to load.
        """
        logger.info(f"Navigating to job search URL: {self.search_url}")
        self.driver.get(self.search_url)
        
        try:
            # Wait for job list execution
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.CLASS_NAME, "jobs-search-results-list"))
            )
            logger.info("Job list loaded.")
            time.sleep(random.uniform(3, 5))
        except TimeoutException:
            logger.error("Timed out waiting for job list to load.")

    def safe_click(self, element):
        """
        Attempts to click an element using standard .click().
        If intercepted, falls back to JavaScript click.
        """
        try:
            element.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", element)
        except Exception as e:
            logger.warning(f"Click failed: {e}")

    def apply_loop(self):
        """
        Iterates through job listings and attempts to apply.
        """
        logger.info("Starting application loop...")
        
        try:
            # Find all job cards in the left sidebar
            job_cards = self.driver.find_elements(By.CSS_SELECTOR, ".job-card-container--clickable")
            
            if not job_cards:
                logger.warning("No job cards found using primary selector. Trying backup selector...")
                job_cards = self.driver.find_elements(By.CSS_SELECTOR, "li.jobs-search-results__list-item")

            logger.info(f"Found {len(job_cards)} jobs on this page.")

            for index, card in enumerate(job_cards):
                try:
                    logger.info(f"Processing job {index + 1}/{len(job_cards)}...")
                    
                    # Scroll element to center to avoid being covered by headers/footers
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", card)
                    time.sleep(1) 
                    self.safe_click(card)
                    
                    # Wait for the details to load on the right
                    time.sleep(random.uniform(2, 4))
                    
                    # Check for "Easy Apply" button
                    try:
                        # Find the apply button container
                        apply_button = self.driver.find_element(By.CLASS_NAME, "jobs-apply-button--top-card")
                        button_text = apply_button.text.strip()
                        
                        if "Easy Apply" in button_text:
                            logger.info("Easy Apply button found. Clicking...")
                            apply_button.click()
                            time.sleep(random.uniform(2, 3))
                            
                            # Handle the application modal logic
                            success = self.handle_application_form()
                            if success:
                                logger.info(f"Successfully applied to job {index + 1}.")
                            else:
                                logger.warning(f"Failed to complete application for job {index + 1}.")
                        else:
                            logger.info(f"Job {index + 1} is 'Apply on company site'. Skipping.")
                    
                    except NoSuchElementException:
                        logger.info(f"No Apply button found for job {index + 1}. Maybe already applied.")
                    
                except Exception as e:
                    logger.error(f"Error processing job card {index + 1}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Critical error in apply_loop: {e}")

    def handle_application_form(self):
        """
        Handles the multi-step modal form for Easy Apply.
        Returns True if successful, False otherwise.
        """
        logger.info("Handling application form...")
        max_steps = 20 # Safety break to avoid infinite loops
        step = 0
        
        while step < max_steps:
            step += 1
            time.sleep(random.uniform(1.5, 3))
            
            try:
                # 1. Check for "Submit Application" button
                submit_buttons = self.driver.find_elements(By.XPATH, "//button[@aria-label='Submit application']")
                if not submit_buttons:
                    # Try alternate text match
                    submit_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Submit application')]")
                
                if submit_buttons:
                    logger.info("Found Submit button. Clicking...")
                    self.safe_click(submit_buttons[0])
                    time.sleep(random.uniform(3, 5))
                    
                    # Close the 'Success' modal if it appears (usually just checking X or Done)
                    try:
                        close_button = self.driver.find_element(By.XPATH, "//button[@aria-label='Dismiss']")
                        self.safe_click(close_button)
                    except:
                        pass
                    return True

                # 2. Check for "Next" or "Review" button
                next_buttons = self.driver.find_elements(By.XPATH, "//button[@aria-label='Continue to next step']")
                if not next_buttons:
                    next_buttons = self.driver.find_elements(By.XPATH, "//button[@aria-label='Review your application']")
                if not next_buttons:
                    next_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Next')]")
                if not next_buttons:
                    next_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Review')]")
                
                if next_buttons:
                    logger.info("Found Next/Review button. Filling form...")
                    self.fill_form_fields()
                    self.safe_click(next_buttons[0])
                    time.sleep(random.uniform(1.5, 3))
                    
                    # Check for errors immediately after clicking Next
                    errors = self.driver.find_elements(By.CLASS_NAME, "artdeco-inline-feedback--error")
                    if errors:
                        logger.warning(f"Form validation errors detected after clicking Next (Found {len(errors)}). Cannot proceed.")
                        # Optional: Log the text of the error to diagnose
                        try:
                            logger.info(f"Error text: {errors[0].text}")
                        except: pass
                        
                        self.discard_application()
                        return False
                    
                    continue
                
                # If neither submit nor next is found, maybe we are stuck or errors exist
                # Check for errors
                errors = self.driver.find_elements(By.CLASS_NAME, "artdeco-inline-feedback--error")
                if errors:
                    logger.warning("Form validation errors detected. Cannot proceed.")
                    self.discard_application()
                    return False
                
                # If nothing recognized, likely finished or stuck
                logger.warning("Unknown state in modal. Attempting to discard.")
                self.discard_application()
                return False

            except Exception as e:
                logger.error(f"Error in form handling step: {e}")
                self.discard_application()
                return False
        
        return False

    def fill_form_fields(self):
        """
        Scans current modal state for inputs and fills them based on config.
        """
        try:
            # Text Inputs
            text_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='number'], textarea")
            for inp in text_inputs:
                try:
                    inp_id = inp.get_attribute("id")
                    if inp_id:
                        labels = self.driver.find_elements(By.CSS_SELECTOR, f"label[for='{inp_id}']")
                        if labels:
                            label_text = labels[0].text.lower()
                            self.enter_text(inp, label_text)
                except Exception:
                    continue

            # Radio Buttons
            fieldsets = self.driver.find_elements(By.TAG_NAME, "fieldset")
            for fs in fieldsets:
                try:
                    legend = fs.find_element(By.TAG_NAME, "legend").text.lower()
                    self.select_radio(fs, legend)
                except:
                    pass
            
            # Select/Dropdowns
            selects = self.driver.find_elements(By.TAG_NAME, "select")
            for sel in selects:
                try:
                    sel_id = sel.get_attribute("id")
                    if sel_id:
                        labels = self.driver.find_elements(By.CSS_SELECTOR, f"label[for='{sel_id}']")
                        if labels:
                            label_text = labels[0].text.lower()
                            self.select_option(sel, label_text)
                except:
                    pass

        except Exception as e:
            logger.warning(f"Error while filling fields: {e}")

    def enter_text(self, element, label_text):
        """Checks config for partial match on label_text and fills element."""
        val = element.get_attribute('value')
        if val: return # Already filled
        
        # Determine input type
        input_type = element.get_attribute("type")
        
        answer_found = None
        for key, answer in self.answers.items():
            if key in label_text:
                answer_found = answer
                break
        
        if answer_found:
            # Handle numeric constraint
            if input_type == "number":
                if "immediate" in answer_found.lower():
                    answer_found = "0"
                else:
                    # Strip non-digits using simple filter
                    digits = "".join(filter(lambda x: x.isdigit() or x == '.', answer_found))
                    if digits:
                        answer_found = digits
            
            try:
                element.clear()
                element.send_keys(answer_found)
            except:
                pass

    def select_radio(self, fieldset, legend_text):
        """Selects radio button based on config or heuristics."""
        
        answer_to_click = None
        
        # 1. Config Match
        for key, answer in self.answers.items():
            if key in legend_text:
                answer_to_click = answer
                break
        
        # 2. Heuristic specific Match (if no config match)
        if not answer_to_click:
            if "sponsorship" in legend_text or "visa" in legend_text:
                answer_to_click = "No"
            elif "citizen" in legend_text or "authorized" in legend_text:
                answer_to_click = "Yes"
            elif "relocate" in legend_text or "commute" in legend_text:
                answer_to_click = "Yes"
        
        if answer_to_click:
            labels = fieldset.find_elements(By.TAG_NAME, "label")
            for lab in labels:
                if answer_to_click.lower() == lab.text.strip().lower():
                    self.safe_click(lab)
                    return
        
        # 3. Fallback: If "Yes/No" question, default strictly.
        # Check if options are just Yes/No
        labels = fieldset.find_elements(By.TAG_NAME, "label")
        options = [l.text.strip().lower() for l in labels]
        if "yes" in options and "no" in options:
            # Default to Yes for unknown "Do you have...?" questions
            for lab in labels:
                if lab.text.strip().lower() == "yes":
                    self.safe_click(lab)
                    return

    def select_option(self, element, label_text):
        """Selects from dropdown."""
        from selenium.webdriver.support.ui import Select
        try:
            select = Select(element)
            
            answer_to_select = None
            for key, answer in self.answers.items():
                if key in label_text:
                    answer_to_select = answer
                    break
            
            # Attempt 1: Config Match
            if answer_to_select:
                try:
                    select.select_by_visible_text(answer_to_select)
                    return
                except:
                    try:
                        select.select_by_value(answer_to_select)
                        return
                    except:
                        pass
            
            # Attempt 2: Heuristics for common proficiency/generic questions
            options = [opt.text.lower() for opt in select.options]
            
            if "professional" in label_text or "proficiency" in label_text:
                # Try to find "Professional" or "Native"
                for i, opt_text in enumerate(options):
                    if "professional" in opt_text or "native" in opt_text:
                        select.select_by_index(i)
                        return

            # Attempt 3: Select the first valid option (index 1) if index 0 is placeholder
            if len(select.options) > 1:
                # Usually index 0 is "Select an option", so pick index 1
                select.select_by_index(1)
                
        except Exception:
            pass

    def discard_application(self):
        """
        Clicks the X button and confirms discard to close the modal.
        """
        try:
            dismiss_btn = self.driver.find_element(By.XPATH, "//button[@aria-label='Dismiss']")
            self.safe_click(dismiss_btn)
            time.sleep(1)
            # Confirm discard
            # Try specific control name first
            try:
                discard_confirm = self.driver.find_element(By.XPATH, "//button[@data-control-name='discard_application_confirm_btn']")
                self.safe_click(discard_confirm)
            except:
                # Backup text match
                discard_confirm = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Discard')]")
                self.safe_click(discard_confirm)
        except:
            pass

    def run(self):
        """
        Main execution method.
        """
        try:
            self.setup_driver()
            self.login()
            self.job_search()
            self.apply_loop()
        except Exception as e:
            logger.critical(f"Bot failed with error: {e}")
        finally:
            if self.driver:
                logger.info("Closing driver...")
                self.driver.quit()

if __name__ == "__main__":
    bot = LinkedinBot()
    bot.run()
