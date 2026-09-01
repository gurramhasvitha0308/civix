import json
import random
import datetime
import pandas as pd
from pathlib import Path

# Seed for reproducible synthetic data generation
random.seed(42)

ALL_STATES_AND_UTS = {
    # 28 States
    "Andhra Pradesh": (14.0, 19.0, 77.0, 84.0, ["Visakhapatnam", "Vijayawada", "Guntur", "Tirupati"]),
    "Arunachal Pradesh": (26.5, 29.5, 91.5, 97.5, ["Itanagar", "Tawang", "Pasighat", "Ziro"]),
    "Assam": (24.5, 28.0, 89.5, 96.0, ["Guwahati", "Silchar", "Dibrugarh", "Jorhat"]),
    "Bihar": (24.5, 27.5, 83.5, 88.0, ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur"]),
    "Chhattisgarh": (17.8, 24.0, 80.2, 84.5, ["Raipur", "Bhilai", "Bilaspur", "Korba"]),
    "Goa": (14.9, 15.8, 73.6, 74.3, ["North Goa (Panaji)", "South Goa (Margao)"]),
    "Gujarat": (20.0, 24.5, 68.5, 74.5, ["Ahmedabad", "Surat", "Vadodara", "Rajkot"]),
    "Haryana": (27.5, 30.8, 74.5, 77.5, ["Gurugram", "Faridabad", "Panipat", "Ambala"]),
    "Himachal Pradesh": (30.3, 33.2, 75.5, 79.0, ["Shimla", "Dharamshala", "Mandi", "Solan"]),
    "Jharkhand": (22.0, 25.3, 83.3, 87.8, ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro"]),
    "Karnataka": (11.5, 18.5, 74.0, 78.5, ["Bengaluru Urban", "Mysuru", "Dharwad", "Belagavi"]),
    "Kerala": (8.3, 12.8, 75.0, 77.5, ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur"]),
    "Madhya Pradesh": (21.2, 26.8, 74.0, 82.8, ["Bhopal", "Indore", "Gwalior", "Jabalpur"]),
    "Maharashtra": (15.5, 22.0, 72.5, 80.8, ["Mumbai", "Pune", "Nagpur", "Nashik", "Thane"]),
    "Manipur": (23.8, 25.7, 93.0, 94.8, ["Imphal East", "Imphal West", "Churachandpur"]),
    "Meghalaya": (25.0, 26.1, 89.8, 92.8, ["Shillong (East Khasi)", "Tura (West Garo)"]),
    "Mizoram": (21.9, 24.5, 92.3, 93.4, ["Aizawl", "Lunglei", "Champhai"]),
    "Nagaland": (25.5, 27.0, 93.3, 95.2, ["Kohima", "Dimapur", "Mokokchung"]),
    "Odisha": (17.8, 22.5, 81.3, 87.5, ["Bhubaneswar", "Cuttack", "Rourkela", "Puri"]),
    "Punjab": (29.5, 32.5, 73.8, 76.8, ["Amritsar", "Ludhiana", "Jalandhar", "Patiala"]),
    "Rajasthan": (23.3, 30.2, 69.5, 78.2, ["Jaipur", "Jodhpur", "Udaipur", "Kota"]),
    "Sikkim": (27.1, 28.1, 88.0, 88.9, ["Gangtok (East Sikkim)", "Namchi (South Sikkim)"]),
    "Tamil Nadu": (8.1, 13.5, 76.2, 80.3, ["Chennai", "Coimbatore", "Madurai", "Salem"]),
    "Telangana": (15.8, 19.8, 77.2, 81.8, ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar"]),
    "Tripura": (22.9, 24.5, 91.1, 92.4, ["Agartala (West Tripura)", "Udaipur (South Tripura)"]),
    "Uttar Pradesh": (23.8, 30.4, 77.0, 84.6, ["Lucknow", "Kanpur", "Varanasi", "Agra", "Prayagraj"]),
    "Uttarakhand": (28.7, 31.5, 77.5, 81.0, ["Dehradun", "Haridwar", "Nainital", "Rishikesh"]),
    "West Bengal": (21.5, 27.2, 86.0, 89.9, ["Kolkata", "Howrah", "Siliguri", "Asansol"]),
    
    # 8 Union Territories
    "Delhi (UT)": (28.4, 28.9, 76.8, 77.3, ["New Delhi", "North Delhi", "South Delhi"]),
    "Jammu & Kashmir (UT)": (32.2, 35.5, 73.5, 77.5, ["Srinagar", "Jammu", "Anantnag"]),
    "Ladakh (UT)": (33.0, 35.5, 76.5, 79.5, ["Leh", "Kargil"]),
    "Puducherry (UT)": (11.8, 12.0, 79.7, 79.9, ["Puducherry", "Karaikal"]),
    "Chandigarh (UT)": (30.7, 30.8, 76.7, 76.8, ["Chandigarh UT"]),
    "Andaman & Nicobar Islands (UT)": (11.5, 13.5, 92.5, 93.0, ["Port Blair (South Andaman)"]),
    "Dadra & Nagar Haveli and Daman & Diu (UT)": (20.3, 20.5, 72.8, 73.1, ["Silvassa", "Daman"]),
    "Lakshadweep (UT)": (10.5, 10.6, 72.6, 72.7, ["Kavaratti"])
}

WORK_TYPES = [
    "Community Hall",
    "Drinking Water Borewell",
    "Road Construction",
    "Solar Street Lighting",
    "Primary School Infrastructure",
    "Public Health Sub-Center"
]

MP_NAMES = [
    "Shri Rajesh Kumar", "Smt. Sunita Patil", "Shri M. K. Stalin",
    "Smt. Anitha Rao", "Shri Suresh Deshmukh", "Shri V. Anand",
    "Shri Ramesh Chand", "Smt. Priya Sharma", "Shri Amit Shahani",
    "Smt. Lakshmi Devi", "Shri Gurpreet Singh", "Shri Tsering Namgyal"
]

AGENCIES = [
    "Public Works Department (PWD)", "Zilla Panchayat",
    "Municipal Corporation", "Rural Development Authority",
    "State Infrastructure Development Corp"
]

WORK_TYPE_COST_RANGES = {
    "Community Hall": (15.0, 45.0),
    "Drinking Water Borewell": (3.0, 8.0),
    "Road Construction": (20.0, 75.0),
    "Solar Street Lighting": (5.0, 15.0),
    "Primary School Infrastructure": (10.0, 35.0),
    "Public Health Sub-Center": (12.0, 40.0)
}

WORK_TYPE_DURATIONS = {
    "Community Hall": (120, 240),
    "Drinking Water Borewell": (30, 60),
    "Road Construction": (90, 180),
    "Solar Street Lighting": (45, 90),
    "Primary School Infrastructure": (90, 150),
    "Public Health Sub-Center": (100, 200)
}

def generate_synthetic_dataset(total_projects=1000):
    projects = []
    expenditures = []
    progress_reports = []

    state_list = list(ALL_STATES_AND_UTS.keys())
    start_date_base = datetime.date(2025, 1, 1)

    for i in range(1, total_projects + 1):
        pid = f"PRJ-{i:04d}"
        
        # Distribute evenly across all 36 States & UTs
        state_name = state_list[(i - 1) % len(state_list)]
        lat_min, lat_max, lon_min, lon_max, districts = ALL_STATES_AND_UTS[state_name]

        district = random.choice(districts)
        constituency = f"{district} Constituency"
        work_type = random.choice(WORK_TYPES)
        mp_name = random.choice(MP_NAMES)
        agency = random.choice(AGENCIES)

        cost_min, cost_max = WORK_TYPE_COST_RANGES[work_type]
        sanctioned_cost = round(random.uniform(cost_min, cost_max), 2)

        dur_min, dur_max = WORK_TYPE_DURATIONS[work_type]
        expected_duration = random.randint(dur_min, dur_max)

        days_offset = random.randint(10, 300)
        sanction_date = start_date_base + datetime.timedelta(days=days_offset)

        lat = round(random.uniform(lat_min, lat_max), 6)
        lon = round(random.uniform(lon_min, lon_max), 6)

        description = f"Construction and installation of {work_type.lower()} under MPLADS at {district}, Ward {random.randint(1, 20)}."

        days_elapsed = (datetime.date(2026, 8, 30) - sanction_date).days
        if days_elapsed <= 0:
            pct_complete = 0.0
            disbursed_ratio = 0.0
        elif days_elapsed >= expected_duration:
            pct_complete = random.choice([80.0, 90.0, 100.0])
            disbursed_ratio = pct_complete / 100.0
        else:
            pct_complete = round(min(95.0, (days_elapsed / expected_duration) * 85.0 + random.uniform(-10, 10)), 1)
            pct_complete = max(0.0, pct_complete)
            disbursed_ratio = min(1.0, (pct_complete / 100.0) + random.uniform(-0.1, 0.1))
            disbursed_ratio = max(0.0, disbursed_ratio)

        projects.append({
            "id": pid,
            "mp_name": mp_name,
            "constituency": constituency,
            "state": state_name,
            "district": district,
            "work_type": work_type,
            "description": description,
            "sanctioned_cost": sanctioned_cost,
            "sanction_date": sanction_date.isoformat(),
            "expected_duration_days": expected_duration,
            "implementing_agency": agency,
            "latitude": lat,
            "longitude": lon,
            "status": "completed" if pct_complete >= 100.0 else "ongoing"
        })

        if disbursed_ratio > 0:
            exp_amount = round(sanctioned_cost * disbursed_ratio, 2)
            expenditures.append({
                "id": len(expenditures) + 1,
                "project_id": pid,
                "date": (sanction_date + datetime.timedelta(days=min(30, max(5, days_elapsed // 2)))).isoformat(),
                "amount": exp_amount,
                "payment_mode": random.choice(["Direct Benefit Transfer", "Bank Transfer"]),
                "vendor_name": f"{district} Infrastructure Services Ltd"
            })

        progress_reports.append({
            "id": len(progress_reports) + 1,
            "project_id": pid,
            "report_date": (sanction_date + datetime.timedelta(days=max(1, days_elapsed))).isoformat(),
            "percent_complete": pct_complete,
            "remarks": f"Site inspection complete. {pct_complete}% physical work verified.",
            "photo_url": f"https://mplads.gov.in/photos/{pid}.jpg"
        })

    # Plant 3 EXPLICIT HIGH RISK PROJECTS (Score >= 0.65)
    
    # 🔴 High Risk 1: PRJ-COST-OUTLIER-001 (Severe Cost Outlier + Delay + Fund Mismatch)
    old_id_5 = projects[5]["id"]
    p_cost = projects[5]
    p_cost["id"] = "PRJ-COST-OUTLIER-001"
    p_cost["work_type"] = "Drinking Water Borewell"
    p_cost["sanctioned_cost"] = 88.50
    p_cost["sanction_date"] = "2025-01-10"
    p_cost["expected_duration_days"] = 30
    p_cost["status"] = "stalled"
    p_cost["description"] = "Installation of single deep drinking water borewell in village square."
    for exp in expenditures:
        if exp["project_id"] == old_id_5 or exp["project_id"] == "PRJ-COST-OUTLIER-001":
            exp["project_id"] = "PRJ-COST-OUTLIER-001"
            exp["amount"] = 84.07
    for pr in progress_reports:
        if pr["project_id"] == old_id_5 or pr["project_id"] == "PRJ-COST-OUTLIER-001":
            pr["project_id"] = "PRJ-COST-OUTLIER-001"
            pr["percent_complete"] = 0.0
            pr["report_date"] = "2025-02-15"
            pr["remarks"] = "Work stalled. 0% completion verified."

    # 🔴 High Risk 2: PRJ-STALLED-002 (Severe Delay + Cost Outlier + Fund Mismatch)
    old_id_15 = projects[15]["id"]
    p_stall = projects[15]
    p_stall["id"] = "PRJ-STALLED-002"
    p_stall["work_type"] = "Public Health Sub-Center"
    p_stall["sanctioned_cost"] = 95.00
    p_stall["sanction_date"] = "2025-01-05"
    p_stall["expected_duration_days"] = 60
    p_stall["status"] = "stalled"
    p_stall["description"] = "Construction and installation of public health sub-center under MPLADS."
    for exp in expenditures:
        if exp["project_id"] == old_id_15 or exp["project_id"] == "PRJ-STALLED-002":
            exp["project_id"] = "PRJ-STALLED-002"
            exp["amount"] = 90.25
    for pr in progress_reports:
        if pr["project_id"] == old_id_15 or pr["project_id"] == "PRJ-STALLED-002":
            pr["project_id"] = "PRJ-STALLED-002"
            pr["percent_complete"] = 0.0
            pr["report_date"] = "2025-03-01"
            pr["remarks"] = "Work stalled due to severe administrative delay. 0% physical progress."

    # 🔴 High Risk 3: PRJ-UTIL-004 (Severe Fund Utilization Mismatch + Cost Outlier + Overdue)
    old_id_35 = projects[35]["id"]
    p_util = projects[35]
    p_util["id"] = "PRJ-UTIL-004"
    p_util["work_type"] = "Road Construction"
    p_util["sanctioned_cost"] = 120.00
    p_util["sanction_date"] = "2025-01-15"
    p_util["expected_duration_days"] = 90
    p_util["status"] = "ongoing"
    p_util["description"] = "Construction of 4-Lane Rigid Pavement Access Road under MPLADS."
    for exp in expenditures:
        if exp["project_id"] == old_id_35 or exp["project_id"] == "PRJ-UTIL-004":
            exp["project_id"] = "PRJ-UTIL-004"
            exp["amount"] = 114.00
    for pr in progress_reports:
        if pr["project_id"] == old_id_35 or pr["project_id"] == "PRJ-UTIL-004":
            pr["project_id"] = "PRJ-UTIL-004"
            pr["percent_complete"] = 5.0
            pr["report_date"] = "2025-04-15"
            pr["remarks"] = "95% funds released but only 5% physical road work completed."

    # Near-Duplicate Pair (Medium Risk / Anomaly Alert)
    old_id_25 = projects[25]["id"]
    p_dup_a = projects[25]
    p_dup_a["id"] = "PRJ-DUP-003A"
    p_dup_a["work_type"] = "Community Hall"
    p_dup_a["state"] = "Karnataka"
    p_dup_a["district"] = "Bengaluru Urban"
    p_dup_a["latitude"] = 12.971600
    p_dup_a["longitude"] = 77.594600
    p_dup_a["description"] = "Construction of Multi-Purpose Community Hall near City Bus Stand Ward 14."
    p_dup_a["sanction_date"] = "2025-05-10"
    for exp in expenditures:
        if exp["project_id"] == old_id_25: exp["project_id"] = "PRJ-DUP-003A"
    for pr in progress_reports:
        if pr["project_id"] == old_id_25: pr["project_id"] = "PRJ-DUP-003A"

    old_id_26 = projects[26]["id"]
    p_dup_b = projects[26]
    p_dup_b["id"] = "PRJ-DUP-003B"
    p_dup_b["work_type"] = "Community Hall"
    p_dup_b["state"] = "Karnataka"
    p_dup_b["district"] = "Bengaluru Urban"
    p_dup_b["latitude"] = 12.971800
    p_dup_b["longitude"] = 77.594800
    p_dup_b["description"] = "Construction of Multi-Purpose Community Hall near City Bus Stand Ward 14."
    p_dup_b["sanction_date"] = "2025-05-15"
    for exp in expenditures:
        if exp["project_id"] == old_id_26: exp["project_id"] = "PRJ-DUP-003B"
    for pr in progress_reports:
        if pr["project_id"] == old_id_26: pr["project_id"] = "PRJ-DUP-003B"

    return projects, expenditures, progress_reports

def save_seed_files():
    data_dir = Path(__file__).parent
    data_dir.mkdir(parents=True, exist_ok=True)

    projects, expenditures, progress_reports = generate_synthetic_dataset(1000)

    with open(data_dir / "seed_projects.json", "w") as f:
        json.dump(projects, f, indent=2)

    with open(data_dir / "seed_expenditures.json", "w") as f:
        json.dump(expenditures, f, indent=2)

    with open(data_dir / "seed_progress_reports.json", "w") as f:
        json.dump(progress_reports, f, indent=2)

    pd.DataFrame(projects).to_csv(data_dir / "seed_projects.csv", index=False)
    print(f"Generated nationwide seed data across all 36 States & UTs: {len(projects)} projects with 3 HIGH RISK projects.")

if __name__ == "__main__":
    save_seed_files()
