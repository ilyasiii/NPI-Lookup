import requests
from pprint import pprint
import re

def get_npi_full_data_by_number(npi_number):
    """Fetch provider using NPI number."""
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
    """Search provider using first, middle (optional), and last name with strict matching."""
    url = f"https://npiregistry.cms.hhs.gov/api/?first_name={first_name}&last_name={last_name}"
    if middle_name:
        url += f"&middle_name={middle_name}"
    url += "&version=2.1"
    
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        if data.get("results"):
            # Apply strict filtering for ALL names (first, last, and middle if provided)
            filtered_results = []
            for provider in data["results"]:
                basic = provider.get("basic", {})
                provider_first = basic.get("first_name", "").strip()
                provider_last = basic.get("last_name", "").strip()
                provider_middle = basic.get("middle_name", "").strip()
                
                # Check if first and last names match exactly
                first_match = provider_first.lower() == first_name.lower()
                last_match = provider_last.lower() == last_name.lower()
                
                # Check middle name match if provided
                middle_match = True  # Default to True if no middle name provided
                if middle_name:
                    middle_match = provider_middle.lower() == middle_name.lower()
                
                # Only include provider if ALL names match exactly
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
    """Search provider using organization name with exact matching."""
    url = f"https://npiregistry.cms.hhs.gov/api/?organization_name={organization_name}&version=2.1"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        if data.get("results"):
            # Apply exact matching for organization names
            filtered_results = []
            for provider in data["results"]:
                basic = provider.get("basic", {})
                provider_org_name = basic.get("organization_name", "").strip()
                
                # Check if organization name matches exactly (case-insensitive)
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


def display_npi_info(result, searched_name=None):
    if result.get("status") == "found":
        if "provider_full_data" in result:
            # Single provider by NPI
            provider = result["provider_full_data"]
            print("\n✅ Provider found by NPI number:\n")
            pprint(provider)
        elif "results" in result:
            print(f"\n✅ Found {len(result['results'])} provider(s)")
            if searched_name:
                print(f"Matching name: {searched_name}")
            print()
            for i, provider in enumerate(result["results"], start=1):
                # Show basic name info for each provider found
                basic = provider.get("basic", {})
                first = basic.get("first_name", "")
                middle = basic.get("middle_name", "")
                last = basic.get("last_name", "")
                full_name = f"{first} {middle} {last}".replace("  ", " ").strip()
                print(f"--- Provider {i}: {full_name} ---")
                pprint(provider)
                print()
    elif result.get("status") == "not found":
        if searched_name:
            print(f"\n❌ No provider found matching: {searched_name}")
        else:
            print("\n❌ No provider found.")
    else:
        print(f"\n⚠️ Error: {result.get('details')}")


# ---------------------------
# Main Program with Options
# ---------------------------
if __name__ == "__main__":
    print("🔍 Smart NPI Lookup")
    
    # Give user two main options
    print("\nChoose search method:")
    print("1. Search by NPI Number or Provider Name")
    print("2. Search by Organization Name")
    
    choice = input("\nEnter your choice (1 or 2): ").strip()
    
    if choice == "1":
        # Option 1: NPI/Name search (existing functionality)
        user_input = input("\nEnter NPI number or full name: ").strip()

        # Check if input is numeric (NPI number)
        if user_input.isdigit():
            print("\n🔎 Searching by NPI number...")
            result = get_npi_full_data_by_number(user_input)
            display_npi_info(result)

        # Otherwise treat as full name
        else:
            # Clean input and split
            name_parts = re.split(r"\s+", user_input)
            if len(name_parts) < 2:
                print("\n⚠️ Please enter at least first and last name.")
            else:
                first_name = name_parts[0]
                last_name = name_parts[-1]  # Take last part as last name
                middle_name = None
                searched_name = ""
                
                # Check if there are middle names
                if len(name_parts) > 2:
                    middle_name = " ".join(name_parts[1:-1])  # Everything between first and last
                    searched_name = f"{first_name} {middle_name} {last_name}"
                    print(f"\n🔎 Searching by name: {searched_name}...")
                    print("⚠️  Strict matching: All names (first, middle, last) must match EXACTLY.")
                else:
                    searched_name = f"{first_name} {last_name}"
                    print(f"\n🔎 Searching by name: {searched_name}...")
                    print("⚠️  Strict matching: Both first and last names must match EXACTLY.")
                
                result = search_npi_full_data_by_name(first_name, last_name, middle_name)
                display_npi_info(result, searched_name)
    
    elif choice == "2":
        # Option 2: Organization search
        organization_name = input("\nEnter organization name: ").strip()
        
        if organization_name:
            print(f"\n🔎 Searching by organization: {organization_name}...")
            result = search_npi_by_organization(organization_name)
            display_npi_info(result)
        else:
            print("\n⚠️ Please enter an organization name.")
    
    else:
        print("\n❌ Invalid choice. Please enter 1 or 2.")






# streamlit run streamlit_new.py --server.port 8501


