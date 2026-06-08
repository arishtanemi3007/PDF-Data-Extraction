BRSR_TAXONOMY_MAP = {
    "Question_01_Energy": {
        "tags": [
            "TotalElectricityConsumptionFromRenewableSources",
            "TotalElectricityConsumptionFromNonRenewableSources",
            "TotalFuelConsumptionFromRenewableSources",
            "TotalFuelConsumptionFromNonRenewableSources",
            "TotalEnergyConsumedFromRenewableSources",
            "TotalEnergyConsumedFromNonRenewableSources",
            "TotalEnergyConsumedFromRenewableAndNonRenewableSources",
            "EnergyIntensityPerRupeeOfTurnover"
        ],
        "expected_unit": "Gigajoule"
    },
    "Question_03_Water": {
        "tags": [
            "WaterWithdrawalBySurfaceWater",
            "WaterWithdrawalByGroundwater",
            "WaterWithdrawalByThirdPartyWater",
            "WaterWithdrawalBySeawaterOrDesalinatedWater",
            "TotalVolumeOfWaterWithdrawal",
            "TotalVolumeOfWaterConsumption",
            "WaterIntensityPerRupeeOfTurnover"
        ],
        "expected_unit": "Kiloliters"
    },
    "Question_06_GHG": {
        "tags": [
            "TotalScope1Emissions",
            "TotalScope2Emissions",
            "TotalScope1AndScope2EmissionsIntensityPerRupeeOfTurnover"
        ],
        "expected_unit": "MtCO2e"
    },
    "Question_08_Waste": {
        "tags": [
            "PlasticWaste",
            "EWaste",
            "BioMedicalWaste",
            "ConstructionAndDemolitionWaste",
            "BatteryWaste",
            "TotalWasteGenerated",
            "TotalWasteRecovered",
            "TotalWasteDisposed"
        ],
        "expected_unit": "Tonne"
    }
}

def clean_extracted_data(raw_records):
    """
    Groups raw key-value pairs from the XBRL dump into 
    our unified, audit-ready data schema structure.
    """
    structured_output = {key: {} for key in BRSR_TAXONOMY_MAP.keys()}
    
    for record in raw_records:
        tag = record["tag"]
        val = record["value"]
        fy = record["fy_ref"]
        unit = record["unit"]
        
        # Cross-reference the tag against our schema groups
        for q_name, q_meta in BRSR_TAXONOMY_MAP.items():
            if tag in q_meta["tags"]:
                if fy not in structured_output[q_name]:
                    structured_output[q_name][fy] = {}
                structured_output[q_name][fy][tag] = {
                    "value": float(val) if val.replace('.','',1).isdigit() else val,
                    "unit": unit
                }
    return structured_output

if __name__ == "__main__":
    import json

    # Mocking a few raw lines straight from your infy_parse_xbrl.txt file
    mock_raw_records = [
        {
            "tag": "TotalElectricityConsumptionFromRenewableSources",
            "value": "582411",
            "fy_ref": "DCYMain",
            "unit": "Gigajoule"
        },
        {
            "tag": "TotalElectricityConsumptionFromRenewableSources",
            "value": "485753",
            "fy_ref": "DPYMain",
            "unit": "Gigajoule"
        },
        {
            "tag": "PlasticWaste",
            "value": "118.91",
            "fy_ref": "DCYMain",
            "unit": "Tonne"
        }
    ]

    print("🚀 Running cleaning pipeline check...")
    cleaned_data = clean_extracted_data(mock_raw_records)
    
    # Print the resulting JSON structure beautifully
    print(json.dumps(cleaned_data, indent=2))