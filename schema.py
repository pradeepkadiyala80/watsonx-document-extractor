schema = [
            {
                "document_type": "Certificate of Origin",
                "document_description": "This is document should have coo number that looks like COO-2020-US-12345, seller/exporter details and buyer/importer details. It also has the details of the list of products traded, origin of verification and trade agreements with validity periods and an official chamber seal.",
                "target_image_width": 1676,
                "enable_text_hints": True,
                "enable_generic_kvp": True,
                "fields": {
                    "coo_number": {
                        "default": "",
                        "example": "COO-2025-US-001234"
                    },
                    "exporter_company": {
                        "default": "",
                        "example": "TechnoMax Electronics Inc."
                    },
                    "exporter_address": {
                        "default": "",
                        "example": "1234 Paradise lane, Austin, TX 72125, USA"
                    },
                    "exporter_telephone": {
                        "default": "",
                        "example": "+1-787-123-4567"
                    },
                    "exporter_email": {
                        "default": "",
                        "example": "myemail@ibm.com"
                    },
                    "importer_company": {
                        "default": "",
                        "example": "Global Electronics Distribution GmbH",
                    },
                    "importer_address": {
                        "default": "",
                        "example": "1212 Destination Rd, Munchen, Germany"
                    },
                    "certifying_body": {
                        "default": "",
                        "example": "U.S. Chamber of Commerce"
                    },
                    "certification_id": {
                        "default": "",
                        "example": "USCC-2024-7890"
                    },
                    "products": {
                        "default": [],
                        "example": [
                            {
                                "item": "1",
                                "description": "Wireless Bluetooth Headphones, Model WH-1000XM4",
                                "quantity": "2,000 Units",
                                "hs_code": "8518.30.20",
                                "unit_value": "$89.50 USD"
                            },
                            {
                                "item": "2",
                                "description": "Smartphone protective cases, various models",
                                "quantity": "5000 units",
                                "hs_code": "3329.90.78",
                                "unit_value": "$12.10 USD"
                            }
                        ]
                    },
                    "country_of_origin": {
                        "default": "",
                        "example": "United States"
                    },
                    "manifacturing_location": {
                        "default": "",
                        "example": "Assembly happened at tecnoMax facility in Austin TX USA"
                    },
                    "origin_criteria": {
                        "default": "",
                        "example": "Substantial transfer occured in USA"
                    },
                    "preferential_treatment": {
                        "default": "",
                        "example": "USMCA Qualified, eligible for reduced tariff"
                    },
                    "tariff_classification": {
                        "default": "",
                        "example": "Most Favored Nation (MFN) status applicable"
                    },
                    "issue_date": {
                        "default": "",
                        "example": "March 15 2025"
                    },
                    "expiry_date": {
                        "default": "",
                        "example": "March 14 2026"
                    },
                    "official_chamber_seal": {
                        "default": False,
                        "example": True
                    }
                }
            }
        ]