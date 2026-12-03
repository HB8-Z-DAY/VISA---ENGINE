import csv
import os

input_file = "anabin_backup.csv"
output_file = "anabin_backup_fixed.csv"
header = ["name", "country", "city", "status", "institution_type", "scraped_at"]

seen = set()
count = 0
duplicates = 0

with open(input_file, "r", encoding="utf-8-sig") as f_in, \
     open(output_file, "w", encoding="utf-8-sig", newline="") as f_out:
    
    writer = csv.DictWriter(f_out, fieldnames=header)
    writer.writeheader()
    
    # Use a simple line reader since there's no header
    reader = csv.reader(f_in)
    for row in reader:
        if len(row) < 5: continue
        
        # Create a unique key (name, country, city)
        # Note: Depending on the CSV format, columns might be shifted. 
        # Looking at the output, it seems to be [name, country, city, status, inst_type, date]
        try:
            name, country, city = row[0], row[1], row[2]
            key = (name.strip(), country.strip(), city.strip())
            
            if key not in seen:
                # If row has exactly 6 elements, use them. 
                # If it has 5, the last one is likely inst_type or status.
                # Adjusting based on my inspection: name, country, city, status, type, date
                if len(row) >= 6:
                    writer.writerow({
                        "name": row[0],
                        "country": row[1],
                        "city": row[2],
                        "status": row[3],
                        "institution_type": row[4],
                        "scraped_at": row[5]
                    })
                else:
                    writer.writerow({
                        "name": row[0],
                        "country": row[1],
                        "city": row[2],
                        "status": row[3],
                        "institution_type": row[4],
                        "scraped_at": ""
                    })
                seen.add(key)
                count += 1
            else:
                duplicates += 1
        except Exception as e:
            continue

print(f"Fixed CSV created. Kept {count} unique records. Removed {duplicates} duplicates.")
