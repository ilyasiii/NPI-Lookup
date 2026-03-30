import streamlit as st
import pandas as pd
from a import get_npi_full_data_by_number, search_npi_full_data_by_name, search_npi_by_organization
import re

# Page configuration
st.set_page_config(
    page_title="NPI Lookup System",
    page_icon="🏥",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #4CAF50, #2196F3);
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
    }
    .provider-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #007bff;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: transform 0.2s, box-shadow 0.2s;
        height: 100%;
    }
    .provider-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }
    .provider-card h4 {
        color: #2c3e50;
        margin-bottom: 10px;
        font-size: 1.2em;
    }
    .provider-card p {
        margin: 5px 0;
        color: #5a6c7d;
    }
    .success-msg {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .error-msg {
        background: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
    }
    .stButton > button {
        background: linear-gradient(90deg, #007bff, #0056b3);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #0056b3, #004085);
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

def display_provider_summary(provider, index):
    """Display provider summary for selection"""
    basic = provider.get('basic', {})
    npi = provider.get('number', 'N/A')
    
    # Get name based on provider type (enumeration_type is at top level)
    if provider.get('enumeration_type') == 'NPI-1':  # Individual
        first = basic.get('first_name', '')
        middle = basic.get('middle_name', '')
        last = basic.get('last_name', '')
        name = f"{first} {middle} {last}".replace('  ', ' ').strip()
        provider_type = "Individual Provider"
    else:  # Organization
        name = basic.get('organization_name', 'Organization Name Not Available')
        provider_type = "Organization"
    
    # Get primary specialty
    taxonomies = provider.get('taxonomies', [])
    specialty = taxonomies[0].get('desc', 'Not specified') if taxonomies else 'Not specified'
    
    status = "Active" if basic.get('status') == 'A' else "Inactive"
    
    return {
        'name': name,
        'npi': npi,
        'type': provider_type,
        'specialty': specialty,
        'status': status,
        'provider_data': provider
    }

def display_provider_card(provider, index, search_type="individual"):
    """Display provider as a clickable card using st.expander for detail view"""
    basic = provider.get('basic', {})
    npi = provider.get('number', 'N/A')
    
    # Get name based on provider type
    if provider.get('enumeration_type') == 'NPI-1':  # Individual
        first = basic.get('first_name', '')
        middle = basic.get('middle_name', '')
        last = basic.get('last_name', '')
        display_name = f"{first} {middle} {last}".replace('  ', ' ').strip()
        provider_type = "👤 Individual Provider"
    else:  # Organization
        display_name = basic.get('organization_name', 'Organization Name Not Available')
        provider_type = "🏢 Organization"
    
    # Get specialty and status
    taxonomies = provider.get('taxonomies', [])
    specialty = taxonomies[0].get('desc', 'Not specified') if taxonomies else 'Not specified'
    status = "🟢 Active" if basic.get('status') == 'A' else "🔴 Inactive"
    
    # Render the card
    with st.container():
        st.markdown(f"""
        <div class="provider-card">
            <h4>{display_name}</h4>
            <p><strong>NPI:</strong> {npi} | <strong>Type:</strong> {provider_type.replace('👤 ', '').replace('🏢 ', '')}</p>
            <p><strong>Specialty:</strong> {specialty}</p>
            <p><strong>Status:</strong> {status.replace('🟢 ', '').replace('🔴 ', '')}</p>
        </div>
        """, unsafe_allow_html=True)

        # Details section using expander (no rerun or session state needed)
        with st.expander("👁️ View Details"):
            st.write("🔄 Fetching detailed information...")
            
            detailed_result = get_npi_full_data_by_number(npi)
            if detailed_result["status"] == "found":
                st.markdown(f"### 📋 Detailed Information for NPI: {npi}")
                display_provider_details(detailed_result["provider_full_data"])
            else:
                st.error(f"❌ Could not fetch details for NPI: {npi}")


def display_provider_details(provider):
    """Display detailed provider information in compact table format"""
    basic = provider.get('basic', {})
    npi = provider.get('number', 'N/A')
    
    # Show NPI prominently at the top
    st.markdown(f"### 🆔 NPI: {npi}")
    
    # Basic Information Table
    basic_info = []
    if provider.get('enumeration_type') == 'NPI-1':  # Individual
        first = basic.get('first_name', '')
        middle = basic.get('middle_name', '')
        last = basic.get('last_name', '')
        name = f"{first} {middle} {last}".replace('  ', ' ').strip()
        
        basic_info = [
            ["Name", name],
            ["Type", "Individual Provider"],
            ["Credentials", basic.get('credential', 'N/A')],
            ["Gender", basic.get('sex', 'N/A')],
            ["Status", "✅ Active" if basic.get('status') == 'A' else "❌ Inactive"],
            ["Enumeration Date", basic.get('enumeration_date', 'N/A')],
            ["Last Updated", basic.get('last_updated', 'N/A')]
        ]
        
        if basic.get('name_prefix'):
            basic_info.insert(1, ["Prefix", basic['name_prefix']])
        if basic.get('name_suffix') and basic['name_suffix'] != '--':
            basic_info.insert(-3, ["Suffix", basic['name_suffix']])
        if basic.get('sole_proprietor'):
            basic_info.append(["Sole Proprietor", basic['sole_proprietor']])
    else:  # Organization
        basic_info = [
            ["Organization Name", basic.get('organization_name', 'N/A')],
            ["Type", "Organization"],
            ["Status", "✅ Active" if basic.get('status') == 'A' else "❌ Inactive"],
            ["Enumeration Date", basic.get('enumeration_date', 'N/A')],
            ["Last Updated", basic.get('last_updated', 'N/A')]
        ]
        if basic.get('certification_date'):
            basic_info.append(["Certification Date", basic['certification_date']])
    
    # Display basic info as table
    basic_df = pd.DataFrame(basic_info, columns=['Field', 'Value'])
    st.subheader("📋 Basic Information")
    st.table(basic_df)
    
    # Taxonomies/Specialties Table
    taxonomies = provider.get('taxonomies', [])
    if taxonomies:
        st.subheader("🏥 Specialties (Taxonomy)")
        # Collect all possible keys from all taxonomy entries
        all_keys = set()
        for tax in taxonomies:
            all_keys.update(tax.keys())
        # Order keys for display (put common ones first)
        preferred = ['desc', 'code', 'primary', 'state', 'license', 'group', 'taxonomy', 'switch', 'classification', 'specialization']
        columns = [k for k in preferred if k in all_keys] + [k for k in all_keys if k not in preferred]
        # Build table rows
        taxonomy_data = []
        for i, tax in enumerate(taxonomies, 1):
            row = {'#': i}
            for col in columns:
                row[col] = tax.get(col, '')
            taxonomy_data.append(row)
        taxonomy_df = pd.DataFrame(taxonomy_data)
        st.table(taxonomy_df)
    else:
        st.subheader("🏥 Specialties (Taxonomy)")
        st.info("No taxonomy information available")
    
    # Addresses Table
    addresses = provider.get('addresses', [])
    if addresses:
        st.subheader("📍 Practice Locations")
        address_data = []
        for i, addr in enumerate(addresses, 1):
            purpose = addr.get('address_purpose', 'Unknown')
            
            # Build address line
            addr_parts = []
            if addr.get('address_1'):
                addr_parts.append(addr['address_1'])
            if addr.get('address_2'):
                addr_parts.append(addr['address_2'])
            address_line = ', '.join(addr_parts) if addr_parts else 'N/A'
            
            # Build city/state/zip
            location_parts = []
            if addr.get('city'):
                location_parts.append(addr['city'])
            if addr.get('state'):
                location_parts.append(addr['state'])
            if addr.get('postal_code'):
                location_parts.append(addr['postal_code'])
            location = ', '.join(location_parts) if location_parts else 'N/A'
            
            phone = addr.get('telephone_number', 'N/A')
            fax = addr.get('fax_number', 'N/A')
            
            address_data.append([
                purpose,
                address_line,
                location,
                phone,
                fax
            ])
        
        address_df = pd.DataFrame(address_data, columns=[
            'Purpose', 'Street Address', 'City, State, ZIP', 'Phone', 'Fax'
        ])
        st.table(address_df)
    
    # Other Names Table
    other_names = provider.get('other_names', [])
    if other_names:
        st.subheader("📝 Other Names")
        other_names_data = []
        for i, name in enumerate(other_names, 1):
            other_type = name.get('type', 'Unknown')
            other_name = name.get('organization_name', 'N/A')
            other_names_data.append([i, other_name, other_type])
        
        other_names_df = pd.DataFrame(other_names_data, columns=['#', 'Name', 'Type'])
        st.table(other_names_df)
    
    # Identifiers Table
    identifiers = provider.get('identifiers', [])
    if identifiers:
        st.subheader("🆔 Other Identifiers")
        identifier_data = []
        for i, identifier in enumerate(identifiers, 1):
            id_desc = identifier.get('desc', 'Unknown')
            id_code = identifier.get('code', 'N/A')
            id_state = identifier.get('state', 'N/A')
            identifier_data.append([i, id_desc, id_code, id_state])
        
        identifier_df = pd.DataFrame(identifier_data, columns=['#', 'Type', 'Identifier', 'State'])
        st.table(identifier_df)

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🏥 NPI Lookup System</h1>
        <p>Search for healthcare providers and organizations</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Search type selection
    search_type = st.radio(
        "Choose search method:",
        ["NPI Number or Provider Name", "Organization Name"]
    )
    
    if search_type == "NPI Number or Provider Name":
        user_input = st.text_input("Enter NPI number or full name:", placeholder="e.g., 1234567890 or John Smith")
        
        if st.button("Search") and user_input:
            user_input = user_input.strip()
            
            # Check if input is numeric (NPI number)
            if user_input.isdigit():
                st.info("🔎 Searching by NPI number...")
                result = get_npi_full_data_by_number(user_input)
                
                if result["status"] == "found":
                    st.markdown('<div class="success-msg">✅ Provider found!</div>', unsafe_allow_html=True)
                    display_provider_details(result["provider_full_data"])
                elif result["status"] == "not found":
                    st.markdown('<div class="error-msg">❌ No provider found with that NPI number.</div>', unsafe_allow_html=True)
                else:
                    st.error(f"Error: {result.get('details', 'Unknown error')}")
            
            else:
                # Search by name
                name_parts = re.split(r"\s+", user_input)
                if len(name_parts) < 2:
                    st.error("⚠️ Please enter at least first and last name.")
                else:
                    first_name = name_parts[0]
                    last_name = name_parts[-1]
                    middle_name = None
                    
                    if len(name_parts) > 2:
                        middle_name = " ".join(name_parts[1:-1])
                        searched_name = f"{first_name} {middle_name} {last_name}"
                        st.info(f"🔎 Searching by name: {searched_name} (Exact matching)")
                    else:
                        searched_name = f"{first_name} {last_name}"
                        st.info(f"🔎 Searching by name: {searched_name} (Exact matching)")
                    
                    result = search_npi_full_data_by_name(first_name, last_name, middle_name)
                    
                    if result["status"] == "found":
                        providers = result["results"]
                        
                        if len(providers) == 1:
                            # Single result - show details directly
                            st.markdown(f'<div class="success-msg">✅ Found exact match for "{searched_name}"</div>', unsafe_allow_html=True)
                            display_provider_details(providers[0])
                        else:
                            # Multiple results - show all as cards
                            st.markdown(f'<div class="success-msg">✅ Found {len(providers)} providers with exact name match "{searched_name}"</div>', unsafe_allow_html=True)
                            st.write("**All matching providers:** (Click 'View Details' on any card)")
                            
                            # Display all providers as cards
                            for i, provider in enumerate(providers):
                                display_provider_card(provider, i, "individual")
                    
                    elif result["status"] == "not found":
                        st.markdown(f'<div class="error-msg">❌ No providers found matching "{searched_name}"</div>', unsafe_allow_html=True)
                        st.info("💡 Try checking the spelling or using different name variations.")
                    else:
                        st.error(f"Error: {result.get('details', 'Unknown error')}")
    
    else:  # Organization search
        org_name = st.text_input("Enter organization name:", placeholder="e.g., Mayo Clinic")
        
        if st.button("Search") and org_name:
            st.info(f"🔎 Searching for organization: {org_name}")
            result = search_npi_by_organization(org_name)
            
            if result["status"] == "found":
                organizations = result["results"]
                
                if len(organizations) == 1:
                    # Single result - show details directly
                    st.markdown(f'<div class="success-msg">✅ Found organization "{org_name}"</div>', unsafe_allow_html=True)
                    display_provider_details(organizations[0])
                else:
                    # Multiple results - show all as cards
                    st.markdown(f'<div class="success-msg">✅ Found {len(organizations)} organizations with exact name match "{org_name}"</div>', unsafe_allow_html=True)
                    st.write("**All matching organizations:** (Click 'View Details' on any card)")
                    
                    # Display all organizations as cards
                    for i, org in enumerate(organizations):
                        display_provider_card(org, i, "organization")
            
            elif result["status"] == "not found":
                st.markdown(f'<div class="error-msg">❌ No organizations found matching "{org_name}"</div>', unsafe_allow_html=True)
                st.info("💡 Try checking the spelling or using different organization name variations.")
            else:
                st.error(f"Error: {result.get('details', 'Unknown error')}")

    # Footer
    st.markdown("---")
    st.markdown("**Note:** This system uses exact name matching to ensure accurate results.")
    st.caption("Data from CMS NPI Registry")

if __name__ == "__main__":
    main()
