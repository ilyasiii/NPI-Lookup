"""
NPI Service - Uses the functions from a.py to provide NPI lookup functionality
"""
import sys
import os
import re

# Add the project root to Python path so we can import from a.py
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)

try:
    from a import (
        get_npi_full_data_by_number,
        search_npi_full_data_by_name,
        search_npi_by_organization
    )
except ImportError as e:
    print(f"Error importing from a.py: {e}")
    # Fallback - implement basic functions if import fails
    import requests
    
    def get_npi_full_data_by_number(npi_number):
        """Fallback implementation"""
        url = f"https://npiregistry.cms.hhs.gov/api/?number={npi_number}&version=2.1"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("results"):
                return {
                    "status": "found",
                    "provider_full_data": data["results"][0]
                }
            else:
                return {"status": "not found"}
        else:
            return {"status": "error", "details": response.text}
    
    def search_npi_full_data_by_name(first_name, last_name, middle_name=None):
        """Fallback implementation with exact matching"""
        url = f"https://npiregistry.cms.hhs.gov/api/?first_name={first_name}&last_name={last_name}"
        if middle_name:
            url += f"&middle_name={middle_name}"
        url += "&version=2.1"
        
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("results"):
                # Apply strict filtering
                filtered_results = []
                for provider in data["results"]:
                    basic = provider.get("basic", {})
                    provider_first = basic.get("first_name", "").strip()
                    provider_last = basic.get("last_name", "").strip()
                    provider_middle = basic.get("middle_name", "").strip()
                    
                    first_match = provider_first.lower() == first_name.lower()
                    last_match = provider_last.lower() == last_name.lower()
                    
                    middle_match = True
                    if middle_name:
                        middle_match = provider_middle.lower() == middle_name.lower()
                    
                    if first_match and last_match and middle_match:
                        filtered_results.append(provider)
                
                if filtered_results:
                    return {
                        "status": "found",
                        "results": filtered_results
                    }
                else:
                    return {"status": "not found"}
            else:
                return {"status": "not found"}
        else:
            return {"status": "error", "details": response.text}
    
    def search_npi_by_organization(organization_name):
        """Fallback implementation with exact matching"""
        url = f"https://npiregistry.cms.hhs.gov/api/?organization_name={organization_name}&version=2.1"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("results"):
                # Apply exact matching
                filtered_results = []
                for provider in data["results"]:
                    basic = provider.get("basic", {})
                    provider_org_name = basic.get("organization_name", "").strip()
                    
                    if provider_org_name.lower() == organization_name.lower():
                        filtered_results.append(provider)
                
                if filtered_results:
                    return {
                        "status": "found",
                        "results": filtered_results
                    }
                else:
                    return {"status": "not found"}
            else:
                return {"status": "not found"}
        else:
            return {"status": "error", "details": response.text}


class NPILookupService:
    """
    Service class that wraps the NPI lookup functions from a.py
    Provides a clean interface for the Django REST API
    """
    
    @staticmethod
    def lookup_by_npi(npi_number):
        """
        Lookup provider by NPI number
        
        Args:
            npi_number (str): The NPI number to search for
            
        Returns:
            dict: Result containing status and provider data
        """
        try:
            result = get_npi_full_data_by_number(str(npi_number))
            return result
        except Exception as e:
            return {
                "status": "error",
                "details": f"Service error: {str(e)}"
            }
    
    @staticmethod
    def lookup_by_name(first_name, last_name, middle_name=None):
        """
        Lookup providers by name with exact matching
        
        Args:
            first_name (str): First name
            last_name (str): Last name
            middle_name (str, optional): Middle name
            
        Returns:
            dict: Result containing status and providers list
        """
        try:
            result = search_npi_full_data_by_name(first_name, last_name, middle_name)
            return result
        except Exception as e:
            return {
                "status": "error",
                "details": f"Service error: {str(e)}"
            }
    
    @staticmethod
    def lookup_by_organization(organization_name):
        """
        Lookup providers by organization name with exact matching
        
        Args:
            organization_name (str): Organization name to search for
            
        Returns:
            dict: Result containing status and organizations list
        """
        try:
            result = search_npi_by_organization(organization_name)
            return result
        except Exception as e:
            return {
                "status": "error",
                "details": f"Service error: {str(e)}"
            }
    
    @staticmethod
    def smart_lookup(query):
        """
        Smart lookup that determines if input is NPI number or name
        
        Args:
            query (str): The search query (NPI number or full name)
            
        Returns:
            dict: Result containing status and provider/providers data
        """
        try:
            query = query.strip()
            
            # Check if input is numeric (NPI number)
            if query.isdigit():
                return NPILookupService.lookup_by_npi(query)
            
            # Otherwise treat as name
            name_parts = re.split(r"\s+", query)
            if len(name_parts) < 2:
                return {
                    "status": "error",
                    "details": "Please provide at least first and last name"
                }
            
            first_name = name_parts[0]
            last_name = name_parts[-1]
            middle_name = None
            
            if len(name_parts) > 2:
                middle_name = " ".join(name_parts[1:-1])
            
            return NPILookupService.lookup_by_name(first_name, last_name, middle_name)
            
        except Exception as e:
            return {
                "status": "error",
                "details": f"Service error: {str(e)}"
            }
