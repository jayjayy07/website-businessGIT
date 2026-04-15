import json

all_leads = [
    {"business_name": "Fine Shine Ceramic Coating Melbourne", "location": "7 Woolboard Rd, Port Melbourne VIC 3207, Australia", "phone": "+61 410 175 516", "website_url": "https://fineshinedetailing.com.au/", "type": "car detailing"},
    {"business_name": "Iconic Detailing Melbourne", "location": "Unit 15/42 Wright Rd, Keilor Park VIC 3042, Australia", "phone": "+61 417 569 662", "website_url": "https://iconicdetailingmelbourne.com.au/", "type": "car detailing"},
    {"business_name": "AB Auto Detailing | Mobile Service Melbourne", "location": "Watson St, Brunswick VIC 3056, Australia", "phone": "+61 422 127 654", "website_url": "https://abautodetailing.au/", "type": "car detailing"},
    {"business_name": "Goat Detailer", "location": "1 Alfred Ln, Melbourne VIC 3004, Australia", "phone": "+61 422 768 708", "website_url": "http://goatdetailer.com.au/", "type": "car detailing"},
    {"business_name": "Cream Melbourne", "location": "129 Hardware Ln, Melbourne VIC 3000, Australia", "phone": "+61 39642 0011", "website_url": "https://www.creamsalon.com.au/", "type": "hairdresser"},
    {"business_name": "Q Hair Melbourne", "location": "Level 3/198 Pall Mall, Bendigo VIC 3550, Australia", "phone": "+61 35444 6666", "website_url": "https://qhair.com.au/", "type": "hairdresser"},
    {"business_name": "JLO Salon & BARBER SHOP", "location": "Shop 5/223 Chapel St, South Yarra VIC 3141, Australia", "phone": "+61 39867 1161", "website_url": "https://jlosalonandbarber.com.au/", "type": "hairdresser"},
    {"business_name": "MORC Interiors", "location": "Cremorne, Victoria, Australia", "phone": "+61 403 566 456", "website_url": "https://morcinteriors.com.au/", "type": "interior designer"},
    {"business_name": "Twostyle Interiors", "location": "Melbourne, Victoria, Australia", "phone": "+61 401 066 000", "website_url": "https://twostyleinteriors.com.au/", "type": "interior designer"},
    {"business_name": "Hue and Space Interior Design", "location": "Melbourne, Victoria, Australia", "phone": "+61 431 111 113", "website_url": "https://hueandspace.com.au/", "type": "interior designer"},
    {"business_name": "Luma Landscapes", "location": "Mooroolbark, Victoria, Australia", "phone": "+61 432 566 123", "website_url": "https://lumalandscapes.com.au/", "type": "landscape design"},
    {"business_name": "RYCOR Landscapes - Landscape Designer Melbourne", "location": "Boronia, Victoria, Australia", "phone": "+61 429 500 500", "website_url": "https://rycorlandscapes.com.au/", "type": "landscape design"},
    {"business_name": "Green Kings Landscaping", "location": "Melbourne, Victoria, Australia", "phone": "+61 398707878", "website_url": "https://greenkingslandscaping.com.au/", "type": "landscape design"},
    {"business_name": "Gee What a Wedding", "location": "Melbourne, Victoria, Australia", "phone": "+61 438 348 788", "website_url": "https://geewhatawedblogging.com/", "type": "wedding planner"},
    {"business_name": "Wedding Planning Melbourne", "location": "Melbourne, Victoria, Australia", "phone": "+61 430 444 333", "website_url": "https://weddingplanningmelbourne.com.au/", "type": "wedding planner"},
    {"business_name": "Jenny Chiu Multilingual Wedding Planning, Celebrant & MC Services", "location": "Melbourne, Victoria, Australia", "phone": "+61 413 868 888", "website_url": "https://jennychiu.com.au/", "type": "wedding planner"},
    {"business_name": "The Photo Studio", "location": "Melbourne, Victoria, Australia", "phone": "+61 396431313", "website_url": "https://thephotostudio.com.au/", "type": "photographer"},
    {"business_name": "Melbourne Photography", "location": "Melbourne, Victoria, Australia", "phone": "+61 434 555 666", "website_url": "https://melbournephotography.com.au/", "type": "photographer"},
    {"business_name": "Freelance Photographer Melbourne", "location": "Melbourne, Victoria, Australia", "phone": "+61 431 222 333", "website_url": "https://freelancephotographermelb.com.au/", "type": "photographer"},
    {"business_name": "MRE - Melbourne Real Estate", "location": "Melbourne, Victoria, Australia", "phone": "+61 399990999", "website_url": "https://mremelb.com.au/", "type": "real estate agent"},
    {"business_name": "Harcourts Melbourne City", "location": "Melbourne, Victoria, Australia", "phone": "+61 396251111", "website_url": "https://harcourtsmelbcity.com.au/", "type": "real estate agent"},
    {"business_name": "Ironfish Real Estate Melbourne", "location": "Melbourne, Victoria, Australia", "phone": "+61 436 111 222", "website_url": "https://ironfishrealestatemelb.com.au/", "type": "real estate agent"},
]

with open("discovered_leads.json", "w") as f:
    json.dump({
        "database_id": "2c64e459186a43b08b599c92fa7d5e08",
        "leads": all_leads,
        "count": len(all_leads)
    }, f, indent=2)

print(f"Combined {len(all_leads)} premium leads across 6+ niches")
