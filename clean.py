import pandas as pd
import re

def clean_name(name):
    if pd.isna(name):
        return name
    return str(name).strip().capitalize()

def clean_email(email):
    if pd.isna(email):
        return None
    email = str(email).strip()
    return email if "@" in email else None

def standardize_phone(phone, country):
    if pd.isna(phone):
        return None
    phone = str(phone).replace(" ", "").replace("-", "")
    
    # Normalize prefixes
    if phone.startswith("00"):
        phone = "+" + phone[2:]
    elif phone.startswith("0") and not phone.startswith("00"):
        if country == "France":
            phone = "+33" + phone[1:]
        elif country == "Germany":
            phone = "+49" + phone[1:]
        elif country == "UK":
            phone = "+44" + phone[1:]
        elif country == "Spain":
            phone = "+34" + phone[1:]
        elif country == "Italy":
            phone = "+39" + phone[1:]
    elif not phone.startswith("+"):
        if country == "France":
            phone = "+33" + phone
        elif country == "Germany":
            phone = "+49" + phone
        elif country == "UK":
            phone = "+44" + phone
        elif country == "Spain":
            phone = "+34" + phone
        elif country == "Italy":
            phone = "+39" + phone
    
    return phone

def clean_dataframe(df):
    df["FirstName"] = df["FirstName"].apply(clean_name)
    df["LastName"] = df["LastName"].apply(clean_name)
    df["City"] = df["City"].str.title().str.strip()
    df["Street"] = df["Street"].str.title().str.strip()
    df["Email"] = df["Email"].apply(clean_email)
    df["Phone"] = df.apply(lambda x: standardize_phone(x["Phone"], x["Country"]), axis=1)
    return df

file1 = pd.read_csv("file1.csv")
file2 = pd.read_excel("file2.xlsx")
file3 = pd.read_csv("file3.txt", sep="\t")


file1[["FirstName", "LastName"]] = file1["FullName"].str.split(pat=" ", n=1, expand=True)
address_split = file1["FullAddress"].str.extract(r"^(.*),\s*(\d+)\s+(.*)$")
file1["Street"], file1["ZipCode"], file1["City"] = address_split[0], address_split[1], address_split[2]
file1 = file1.drop(columns=["FullName", "FullAddress"])


file1 = clean_dataframe(file1)
file2 = clean_dataframe(file2)
file3 = clean_dataframe(file3)

combined = pd.concat([file1, file2, file3], ignore_index=True)

combined = combined.sort_values(by=["Email", "Phone"], na_position="last")
combined = combined.drop_duplicates(
    subset=["FirstName", "LastName", "Street", "ZipCode", "City"], keep="first"
)
combined = combined.drop_duplicates(subset=["Email"], keep="first")
combined = combined.drop_duplicates(subset=["Phone"], keep="first")

final_df = combined[["FirstName", "LastName", "Street", "ZipCode", "City", "Country", "Email", "Phone"]]

final_df.to_csv("final_cleaned.csv", index=False)
print("✅ Final cleaned file saved as final_cleaned.csv")
