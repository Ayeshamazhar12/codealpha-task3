import os
import re
import shutil
import requests
from pathlib import Path
from datetime import datetime

class EmailExtractor:
    """Automates extraction of email addresses from text files."""
    
    # Email regex pattern - matches most standard email formats
    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    
    def __init__(self, input_file, output_file, remove_duplicates=True, create_backup=True):
        """
        Initialize the EmailExtractor.
        
        Args:
            input_file (str): Path to the input text file
            output_file (str): Path to the output text file
            remove_duplicates (bool): Whether to remove duplicate emails
            create_backup (bool): Whether to create a backup of input file
        """
        self.input_file = input_file
        self.output_file = output_file
        self.remove_duplicates = remove_duplicates
        self.create_backup = create_backup
        self.emails_found = []
        self.extraction_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def validate_input_file(self):
        """Check if input file exists and is readable."""
        if not os.path.exists(self.input_file):
            raise FileNotFoundError(f"Input file '{self.input_file}' not found.")
        
        if not os.path.isfile(self.input_file):
            raise ValueError(f"'{self.input_file}' is not a file.")
        
        if not os.access(self.input_file, os.R_OK):
            raise PermissionError(f"No read permission for '{self.input_file}'.")
        
        return True
    
    def create_file_backup(self):
        """Create a backup of the input file."""
        try:
            backup_path = f"{self.input_file}.backup"
            shutil.copy2(self.input_file, backup_path)
            print(f"✓ Backup created: {backup_path}")
            return backup_path
        except Exception as e:
            print(f"✗ Could not create backup: {e}")
            return None
    
    def extract_emails(self):
        """Extract email addresses from the input file."""
        try:
            with open(self.input_file, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Find all email addresses using regex
            emails = re.findall(self.EMAIL_PATTERN, content)
            
            # Remove duplicates if requested
            if self.remove_duplicates:
                emails = list(set(emails))
                emails.sort()  # Sort alphabetically for consistency
            
            self.emails_found = emails
            print(f"✓ Extraction complete: {len(emails)} unique email(s) found")
            return emails
        
        except UnicodeDecodeError:
            print("✗ Error: File encoding issue. Trying with 'latin-1' encoding...")
            with open(self.input_file, 'r', encoding='latin-1') as file:
                content = file.read()
            emails = re.findall(self.EMAIL_PATTERN, content)
            if self.remove_duplicates:
                emails = list(set(emails))
                emails.sort()
            self.emails_found = emails
            return emails
        
        except Exception as e:
            raise Exception(f"Error reading file: {e}")
    
    def save_emails(self, include_metadata=True):
        """
        Save extracted emails to output file.
        
        Args:
            include_metadata (bool): Whether to add timestamp and count
        """
        try:
            with open(self.output_file, 'w', encoding='utf-8') as file:
                if include_metadata:
                    file.write(f"# Email Extraction Report\n")
                    file.write(f"# Extracted on: {self.extraction_timestamp}\n")
                    file.write(f"# Source file: {self.input_file}\n")
                    file.write(f"# Total emails: {len(self.emails_found)}\n")
                    file.write(f"# Duplicates removed: {self.remove_duplicates}\n")
                    file.write("-" * 50 + "\n\n")
                
                for email in self.emails_found:
                    file.write(email + "\n")
            
            print(f"✓ Emails saved to: {self.output_file}")
            print(f"  Total emails: {len(self.emails_found)}")
            return True
        
        except IOError as e:
            raise IOError(f"Error writing to output file: {e}")
    
    def get_file_info(self):
        """Get information about the input and output files."""
        input_size = os.path.getsize(self.input_file) / 1024  # Size in KB
        
        info = {
            'input_file': self.input_file,
            'input_size_kb': round(input_size, 2),
            'output_file': self.output_file,
            'emails_extracted': len(self.emails_found),
            'timestamp': self.extraction_timestamp
        }
        return info
    
    def run(self):
        """Execute the complete email extraction workflow."""
        print("\n" + "="*50)
        print("EMAIL EXTRACTOR - TASK AUTOMATION")
        print("="*50 + "\n")
        
        try:
            # Step 1: Validate input file
            print("Step 1: Validating input file...")
            self.validate_input_file()
            print(f"✓ File validated: {self.input_file}\n")
            
            # Step 2: Create backup (optional)
            if self.create_backup:
                print("Step 2: Creating backup...")
                self.create_file_backup()
                print()
            
            # Step 3: Extract emails
            print("Step 3: Extracting emails...")
            self.extract_emails()
            print()
            
            # Step 4: Save results
            print("Step 4: Saving extracted emails...")
            self.save_emails(include_metadata=True)
            print()
            
            # Step 5: Summary
            print("Step 5: Summary")
            info = self.get_file_info()
            for key, value in info.items():
                print(f"  {key}: {value}")
            
            print("\n" + "="*50)
            print("✓ Task completed successfully!")
            print("="*50 + "\n")
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            return False
        
        return True


def main():
    """Main function to run the email extractor."""
    
    # Configuration - Modify these paths as needed
    INPUT_FILE = "sample_data.txt"  # Your input file
    OUTPUT_FILE = "extracted_emails.txt"  # Your output file
    
    # Create an instance of the extractor
    extractor = EmailExtractor(
        input_file=INPUT_FILE,
        output_file=OUTPUT_FILE,
        remove_duplicates=True,
        create_backup=True
    )
    
    # Run the extraction
    success = extractor.run()
    
    return success


if __name__ == "__main__":
    main()