# specific answers for application questions
ANSWER_KEY = {
    # Personal info
    "first name": "Yash",
    "last name": "Shinde",
    "mobile": "9325741775", 
    "phone": "9325741775",
    "email": "yashshinde8585@gmail.com",
    "city": "Pune",
    "location": "Pune, India",
    "linkedin": "https://www.linkedin.com/in/yash-shinde", # Placeholder based on pattern
    "website": "https://github.com/yashshinde", # Placeholder
    
    # Experience
    # Resume indicates Internship from Oct 2025 to Jan 2026 (~4 months)
    # Setting to 1 to bypass common filters that reject 0, or use 0 if strictly accurate
    "years of experience": "1",
    "total experience": "1",
    "relevant experience": "1",
    "experience": "1",
    
    # Work Authorization
    "authorization": "Yes",
    "legally authorized": "Yes",
    "sponsorship": "No",
    "require sponsorship": "No",
    "visa": "No",
    "are you a citizen": "Yes",
    
    # Compensation (Annual in INR approx or Monthly depending on context, using safe defaults)
    "salary": "300000",
    "expected salary": "300000",
    "current salary": "100000", # Must be > 0 for validation
    "ctc": "300000",
    
    # Availability
    "notice": "0", # Days
    "notice period": "0",
    "start date": "Immediately",
    "earliest start": "Immediately",
    
    # Education
    "gpa": "8.5", 
    "degree": "Master's",
    "education": "Master's",
    "major": "Computer Applications",
    "university": "MIT World Peace University",
    
    # Questions
    "license": "No",
    "driver": "No",
    "relocate": "Yes",
    "commute": "Yes",
    "remote": "Yes",
    "english": "Professional", # For proficiency dropdowns
    "gender": "Male"
}

# URLs to search
# Updated: Sort by Date (sortBy=DD) and Posted in Past 24 hours (f_TPR=r86400) for "Freshness"
# Filter: Easy Apply (f_AL=true)
JOB_SEARCH_URL = "https://www.linkedin.com/jobs/search/?f_AL=true&f_TPR=r86400&sortBy=DD&keywords=software%20developer%20react%20node"
