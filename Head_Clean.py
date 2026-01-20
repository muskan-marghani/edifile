'''
Here are super simple one-line summaries for each segment in EDI 852, just like the N1 example:

- **ISA** = "The envelope opener – who is sending, who is receiving, and basic rules for the whole transmission"
- **GS** = "The group header – bundles multiple reports together from the same sender/receiver on the same day"
- **ST** = "Start of one single report – says 'Here begins one 852 document'"
- **XQ** = "Report details – what time period and type of data this 852 report covers (e.g., weekly sales)"
- **N9** = "Extra note or label – adds helpful reference info like department number or product description"
- **N1** = "Who/Where this report is about – identifies the store, warehouse, buyer, or reporting location"

'''
import csv
import os

from importlib_metadata import files

global current_product_id
global activity_code
global line_number
#Extract XQ details
def extract_xq(xq_segment:str,summary_file:str)->dict:

    transaction_handling_codes={
        "L":"Apply on Account",
        "G":"Plan Order(s) and Ship Product",
        "J":"Payment Requested (Adjustment to Account)",
        "Z":"Mutually Defined",
        "M":"Memo/Additional Remittance Detail",
        "P":"Prenotification of Future Transfers",
        "K":"Reimbursement to Follow",
        "N":"Check Issuance Notice",
        "A":"Off Invoice (Deduction from Original Invoice)",
        "Q":"Credit Due, Payment Being Issued",
        "D":"Make Payment Only",
        "T":"Adjustment Requested",
        "O":"Deduct from Next Remittance",
        "B":"Debit/Credit Advice No Remittance Detail",
        "R":"Recurring Debit Authorization",
        "E":"Debit/Credit Advice with Remittance Detail",
        "U":"Split Payment and Remittance",
        "H":"Notification Only",
        "X":"Handling Party's Option to Split Payment and Remittance",
        "C":"Payment Accompanies Remittance Advice",
        "S":"Single Debit Authorization",
        "F":"Plan and Submit Suggested Purchase Order(s)",
        "I":"Remittance Information Only"
    }
     
    if not xq_segment.startswith("XQ"):
        raise ValueError("Input is not a valid XQ segment (must start with 'XQ')")
     
    elements = xq_segment.strip().rstrip('~').split('*')
    
    # elements[0] will be "XQ"
    if elements[0] != "XQ" or len(elements) < 3:
        raise ValueError("Invalid or incomplete XQ segment")
    
    xq_data={
        "Transaction Handling Code": transaction_handling_codes.get(elements[1].strip(),"Unknown Code"),
        "Start Date": elements[2].strip(),
       "End Date": elements[3].strip() if len(elements) > 3 and elements[3].strip() else None

    }

    with open(summary_file,'a') as f:
        f.write("\nXQ Segment Summary:   When this report is for\n")
        f.write(f"Transaction Handling Code : {elements[1].strip()} , {xq_data['Transaction Handling Code']}\n")
        f.write(f"Start Date : {xq_data['Start Date']}\n")
        f.write(f"End Date : {xq_data['End Date']}\n")
    return xq_data
        
#Extracted ISA function
def extract_isa(isa_segment: str, summary_file: str) -> dict:

    if not isa_segment.startswith("ISA"):
        raise ValueError("Input is not a valid ISA segment (must start with 'ISA')")

    elements = isa_segment.strip().rstrip('~').split('*')
    
    # elements[0] will be "ISA"
    if elements[0] != "ISA" or len(elements) < 17:
        raise ValueError("Invalid or incomplete ISA segment")
    
    # Extract fields ISA01 to ISA14 (indices 1 to 14)
    isa_data = {
        "Authorization Info Qualifier": elements[1].strip(),   # Authorization Info Qualifier
        "Authorization Information": elements[2].strip(),   # Authorization Information
        "Security Info Qualifier": elements[3].strip(),   # Security Info Qualifier
        "Security Information": elements[4].strip(),   # Security Information
        "Sender ID Qualifier": elements[5].strip(),   # Sender ID Qualifier
        "Sender ID": elements[6].strip(),   # Sender ID
        "Receiver ID Qualifier": elements[7].strip(),   # Receiver ID Qualifier
        "Receiver ID": elements[8].strip(),   # Receiver ID
        "Interchange Date (YYMMDD)": elements[9].strip(),   # Interchange Date (YYMMDD)
        "Interchange Time (HHMM)": elements[10].strip(),  # Interchange Time (HHMM)
        "Repetition Separator (modern) or Standards ID (legacy)": elements[11].strip(),  # Repetition Separator (modern) or Standards ID (legacy)
        "Interchange Control Version Number": elements[12].strip(),  # Interchange Control Version Number
        "Interchange Control Number": elements[13].strip(),  # Interchange Control Number
        "Acknowledgment Requested (0 or 1)": elements[14].strip(),  # Acknowledgment Requested (0 or 1)
        "Usage Indicator (P or T)": elements[15].strip(),  # Usage Indicator (P or T)
        "Component Element Separator": elements[16].strip()  # Component Element Separator

    }

    with open(summary_file, 'w') as f:
        f.write("ISA Segment Summary: Setup for the activity details\n")
        f.write(f"Sender ID: {isa_data['Sender ID']}\n")
        f.write(f"Receiver ID: {isa_data['Receiver ID']}\n")
        f.write(f"Interchange Date: {isa_data['Interchange Date (YYMMDD)']}\n")
        f.write(f"Interchange Time: {isa_data['Interchange Time (HHMM)']}\n")
        f.write(f"Control Number: {isa_data['Interchange Control Number']}\n")
    f.close()

    # Optional: Add detected delimiters
    component_separator = elements[16]  # ISA16 is the component separator
    isa_data["_delimiters"] = {
        "element_separator": '*',
        "component_separator": component_separator,
    }

    return isa_data


#Extracted GDS function
def extract_gs(gs_segment: str , summary_file: str) -> dict:

    functional_id_codes = {
        "PO": "Purchase Order",
        "IN": "Invoice",
        "SH": "Shipping Notice",
        "PR": "Purchase Request",
        "RA": "Remittance Advice",
        "HC": "Health Care Claim",
        "PD": "Product Activity Data",
        "SI": "Sales Invoice"
    }
    

    if not gs_segment.startswith("GS"):
        raise ValueError("Input is not a valid GS segment (must start with 'GS')")

    elements = gs_segment.strip().rstrip('~').split('*')
    
    # elements[0] will be "GS"
    if elements[0] != "GS" or len(elements) < 9:
        raise ValueError("Invalid or incomplete GS segment")
    
    # Extract fields GS01 to GS08 (indices 1 to 8)
    gs_data = {
        "Functional ID Code": elements[1].strip(),   # Functional ID Code
        "Application Sender_s Code": elements[2].strip(),   # Application Sender's Code
        "Application Receiver_s Code": elements[3].strip(),   # Application Receiver's Code
        "Date (CCYYMMDD)": elements[4].strip(),   # Date (CCYYMMDD)
        "Time (HHMM)": elements[5].strip(),  # Time (HHMM)
        "Group Control Number": elements[6].strip(),  # Group Control Number
        "Responsible Agency Code": elements[7].strip(),  # Responsible Agency Code
        "Version/Release/Industry Identifier Code": elements[8].strip()  # Version/Release/Industry Identifier Code

    }

    with open(summary_file, 'a') as f:
        f.write("\nGS Segment Summary:   Particular Group Information\n")
        f.write(f"Functional ID Code: {gs_data['Functional ID Code']} , {functional_id_codes.get(gs_data['Functional ID Code'], 'Unknown')}\n")
        f.write(f"Date: {gs_data['Date (CCYYMMDD)']}\n")
        f.write(f"Time: {gs_data['Time (HHMM)']}\n")
        f.write(f"Group Control Number: {gs_data['Group Control Number']}\n")
    f.close()

    return gs_data

#Extract N9 function
def extract_n9(n9_segment: str, summary_file: str) -> dict:
    referenceId_qualifiers = {
        "DP":"Department Number",
        "IV":"Invoice Number",
        "PO":"Purchase Order Number",
        "VN":"Vendor Number"
}
    if not n9_segment.startswith("N9"):
        raise ValueError("Input is not a valid N9 segment (must start with 'N9')")

    elements = n9_segment.strip().rstrip('~').split('*')

    
    # elements[0] will be "N9"
    if elements[0] != "N9" or len(elements) < 3:
        raise ValueError("Invalid or incomplete N9 segment")
    
    # Extract fields N901 and N902 (indices 1 and 2)
    n9_data = {
        "Reference ID Qualifier": elements[1].strip(),   # Reference ID Qualifier
        "Reference ID": elements[2].strip(),   # Reference ID
        "Custom Information": elements[3].strip() if len(elements) > 3 else None,   # Custom Information
        "Date": elements[4].strip() if len(elements) > 4 else None ,  # Date
        "Time":  elements[5].strip() if len(elements) > 5 else None + elements[6].strip() if len(elements) > 6 else None , # Time
        "Reference Identifier (Composite)  1  [Q]: ": elements[7].strip() if len(elements) > 7 else None ,  # Reference Identifier (Composite)
        "Reference Identifier (Composite)  1  [ID]: ": elements[8].strip() if len(elements) > 8 else None,   # Reference Identifier (Composite)
        "Reference Identifier (Composite)  2  [Q]: ": elements[7].strip() if len(elements) > 7 else None ,  # Reference Identifier (Composite)
        "Reference Identifier (Composite)  2  [ID]: ": elements[8].strip() if len(elements) > 8 else None,   # Reference Identifier (Composite)
        "Reference Identifier (Composite)  3  [Q]: ": elements[7].strip() if len(elements) > 7 else None ,  # Reference Identifier (Composite)
        "Reference Identifier (Composite)  3  [ID]: ": elements[8].strip() if len(elements) > 8 else None   # Reference Identifier (Composite)


        

    }

    with open(summary_file, 'a') as f:
        f.write("\nN9 Segment Summary:  Extra note or label\n")
        f.write(f"Reference ID Qualifier: {n9_data['Reference ID Qualifier']}, {referenceId_qualifiers.get(n9_data['Reference ID Qualifier'], 'Unknown')}\n")
        f.write(f"Reference ID: {n9_data['Reference ID']}\n")
        f.write(f"Custom Information: {n9_data['Custom Information']}\n")
        f.write(f"Date: {n9_data['Date']}\n")
        f.write(f"Time: {n9_data['Time']}\n")
        f.write(f"Reference Identifier 1: {n9_data['Reference Identifier (Composite)  1  [Q]: ']} , {n9_data['Reference Identifier (Composite)  1  [ID]: ']}\n")
        f.write(f"Reference Identifier 2: {n9_data['Reference Identifier (Composite)  2  [Q]: ']} , {n9_data['Reference Identifier (Composite)  2  [ID]: ']}\n")
        f.write(f"Reference Identifier 3: {n9_data['Reference Identifier (Composite)  3  [Q]: ']} , {n9_data['Reference Identifier (Composite)  3  [ID]: ']}\n")
    f.close()

    return n9_data
    
#Extract N1 function
def extract_n1(n1_segment: str, summary_file: str) -> dict:
    EntityIdentifierCode ={
        "RL":"Reporting Location",
        "BT":"Bill-to-Party",
        "ST":"Ship-to-Party",
        "SF":"Ship-from-Party"
    }
    if not n1_segment.startswith("N1"):
        raise ValueError("Input is not a valid N1 segment (must start with 'N1')")

    elements = n1_segment.strip().rstrip('~').split('*')
    
    # elements[0] will be "N1"
    if elements[0] != "N1" or len(elements) < 3:
        raise ValueError("Invalid or incomplete N1 segment")
    
    # Extract fields N101 to N103 (indices 1 to 3)
    n1_data = {
        "Entity Identifier Code": elements[1].strip(),   # Entity Identifier Code
        "Name": elements[2].strip(),   # Name
        "Identification Code Qualifier": elements[3].strip() if len(elements) > 3 else None,   # Identification Code Qualifier
        "Identification Code": elements[4].strip() if len(elements) > 4 else None   # Identification Code

    }

    with open(summary_file, 'a') as f:
        f.write("\nN1 Segment Summary:  Who/Where this report is about\n")
        f.write(f"Entity Identifier Code: {n1_data['Entity Identifier Code']}, {EntityIdentifierCode.get(n1_data['Entity Identifier Code'], 'Unknown')}\n")
        f.write(f"Name: {n1_data['Name']}\n")
    f.close()

    return n1_data

#Extract ST function
def extract_st(st_segment: str, summary_file: str) -> dict:
    TransactionSetIdentifierCodes ={
        "850":"Purchase Order",
        "810":"Invoice",
        "856":"Shipping Notice",
        "852":"Product Activity Data",
        "820":"Payment Order/Remittance Advice"
    }
    if not st_segment.startswith("ST"):
        raise ValueError("Input is not a valid ST segment (must start with 'ST')")

    elements = st_segment.strip().rstrip('~').split('*')
    
    # elements[0] will be "ST"
    if elements[0] != "ST" or len(elements) < 2:
        raise ValueError("Invalid or incomplete ST segment")
    
    # Extract fields ST01 and ST02 (indices 1 and 2)
    st_data = {
        "Transaction Set Identifier Code": elements[1].strip(),   # Transaction Set Identifier Code
        "Transaction Set Control Number": elements[2].strip() if len(elements) > 2 else None   # Transaction Set Control Number

    }

    with open(summary_file, 'a') as f:
        f.write("\nST Segment Summary:  Start of the whole message\n")
        f.write(f"Transaction Set Identifier Code: {st_data['Transaction Set Identifier Code']}, {TransactionSetIdentifierCodes.get(st_data['Transaction Set Identifier Code'], 'Unknown')}\n")
        f.write(f"File Number: {st_data['Transaction Set Control Number']}\n")
    f.close()

    return st_data


def extract_product_info(line:str)->dict:
    #Example line :LIN*1*EN*3349666007914
    if not line.startswith("LIN"):
        raise ValueError("Input is not a valid LIN segment (must start with 'LIN')")
    elements = line.strip().rstrip('~').split('*')
    lin_data={
        "LIN Number": elements[1].strip(),  
        "Product ID Type": elements[2].strip(),
        "Product ID": elements[3].strip()
    }
    global current_product_id 
    global line_number
    current_product_id = lin_data["Product ID"]
    line_number=elements[1].strip()
global price
def extract_ctp(ctp_segment: str, summary_file: str) -> dict:

    
    customer_type_codes = {
        "DI":"Distributor",
        "RE":"Retailer",
        "WH":"Wholesaler"

    }

    price_type_codes = {
        "RTL":"Retail Price",
        "WHO":"Wholesale Price",
        "DIS":"Discounted Price",
        "NET":"Net Price"
    }
    if not ctp_segment.startswith("CTP"):
        raise ValueError("Input is not a valid CTP segment (must start with 'CTP')")

    elements = ctp_segment.strip().rstrip('~').split('*')
    
    # elements[0] will be "CTP"
    if elements[0] != "CTP" or len(elements) < 2:
        raise ValueError("Invalid or incomplete CTP segment")
    ctp_data = {
        "Customer Type": elements[1].strip() if len(elements) > 1 else None,
        "Price Type": elements[2].strip() if len(elements) > 2 else None,
        "Price": elements[3].strip() if len(elements) > 3 else None,

    }

    global price
    price=ctp_data["Price"]
    with open(summary_file, 'a') as f:
        f.write("\nCTP Segment Summary:  Pricing details\n")
        f.write(f"Customer Type: {ctp_data['Customer Type']}, {customer_type_codes.get(ctp_data['Customer Type'], 'Unknown')}\n")
        f.write(f"Price Type: {ctp_data['Price Type']}, {price_type_codes.get(ctp_data['Price Type'], 'Unknown')}\n")
        f.write(f"Price: {ctp_data['Price']}\n")
    return ctp_data   

def extract_activity_info(line:str)->dict:
    Activity_quantity_qualifiers={
        "QA":"Quantity Available",
        "QS":"Quantity Sold",
        "QH":"Quantity on Hand",
        "QC":"Quantity Committed",
        "QT":"Quantity Transferred",
        "QO":"Quantity Ordered"
    }
    #Example line :ZA*QA
    if not line.startswith("ZA"):
        raise ValueError("Input is not a valid ZA segment (must start with 'ZA')")
    elements = line.strip().rstrip('~').split('*')
    global activity_code
    activity_code=elements[1].strip()
  

    return None

import csv
import os
import csv
import os

def extract_sdq_info(line: str, product_id: str, activity_code: str, csv_file: str, write_header: bool = False,line_number=None,price=None) -> dict:

    if not line.strip().startswith("SDQ"):
        raise ValueError("Input is not a valid SDQ segment (must start with 'SDQ')")

    elements = line.strip().rstrip('~').split('*')

    if len(elements) < 4 or (len(elements) - 3) % 2 != 0:
        raise ValueError("Invalid SDQ format: incomplete location-quantity pairs")
  

    # Extract store-quantity pairs and include activity_code in each row
    rows_to_save = []
    for i in range(3, len(elements), 2):
        if i + 1 >= len(elements):
            break
        store_id = elements[i].strip()
        quantity = elements[i + 1].strip()
        # Now each row has 4 values: product, store, qty, activity
        rows_to_save.append([line_number,product_id, store_id, quantity, activity_code,price])

    # Save to CSV with activity_code column
    file_exists = os.path.isfile(csv_file)
    with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Write header only once (when file is new or forced)
        if not file_exists or write_header:
            writer.writerow(["Line Number","product_id" ,"store_id", "quantity","activity_code","Price"])
        
        writer.writerows(rows_to_save)

    # Return parsed info (optional, for debugging or further use)
    return {
        "Line Number": line_number,
        "product_id": product_id,
        "activity_code": activity_code,
        
        "stores": [
            {"store_id": row[1], "quantity": row[2]} for row in rows_to_save
        ]
    }


def get_edi_solve(edi_file:str,summary_file:str,csv_file:str)->None:
    with open(edi_file,'r') as f:
        content = f.read()
    
    lines = content.split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Strip trailing > if present (from some files)
        line = line.rstrip('> ')
        parts = line.split('*')
        if not parts:
            continue
        
        segment = parts[0]
        if segment == 'LIN':
            extract_product_info(line)
        elif segment == 'ZA':
            extract_activity_info(line)
        elif segment == 'SDQ':
            extract_sdq_info(line=line,product_id=current_product_id,csv_file=csv_file,activity_code=activity_code,line_number=line_number,price=price)
        elif segment == 'ISA':
            extract_isa(line,summary_file)
        elif segment == 'GS':
            extract_gs(line,summary_file)
        elif segment == 'ST':
            extract_st(line,summary_file)
        elif segment == 'N1':
            extract_n1(line,summary_file)
        elif segment == 'N9':
            extract_n9(line,summary_file)
        elif segment == 'XQ':
            extract_xq(line,summary_file)
        elif segment == 'CTP':
            extract_ctp(line,summary_file)
           
        
        
      
    return None   

import re
import os



def get_extraction():
    files= os.listdir('.')
    for file in files:  
        base_name = os.path.splitext(file)[0]
        summary_file = f"{base_name}_summary.txt"
        
        csv_file = f"{base_name}_sdq.csv"
        if file.lower().endswith('.txt'):
            print(f"Processing file: {file}")
            get_edi_solve(edi_file=file,summary_file=summary_file,csv_file=csv_file)
            print(f"Summary written to: {summary_file}")
            
            print(f"SDQ data written to: {csv_file}")

get_extraction()
