"""Generate synthetic demo data for Project SHIELD. Run once before starting the app."""

import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)


def generate_transcripts():
    """Generate 20 transcripts: 15 scam variations + 5 legitimate conversations."""

    scams = [
        # Digital Arrest scams
        "Hello, am I speaking to Mr. Sharma? This is Inspector Verma from Mumbai Cyber Crime Branch. We have intercepted a parcel from Cambodia in your name containing 500 grams of MDMA and 3 fake passports. A case has been registered under NDPS Act. You are now under digital arrest. Do not disconnect this call or leave your room. We will connect you to the CBI officer. You must transfer Rs 2,50,000 to our RBI safe account for verification within the next 30 minutes or a team will come to arrest you.",
        "Namaste, main Sub-Inspector Rakesh bol raha hoon, Delhi Police Cyber Cell se. Aapke Aadhaar number se 17 bank accounts khole gaye hain aur Rs 8 crore ka money laundering case register hua hai. Aap abhi digital arrest mein hain. Camera on rakhiye, kisi ko phone mat kijiye. Aapko apni innocence prove karne ke liye Rs 1,00,000 hamare safe account mein bhejne honge.",
        "This is Senior Officer Priya Nair calling from the Narcotics Control Bureau, Delhi. Your phone number has been used in a drug trafficking case linked to an international syndicate. We have a non-bailable warrant ready. You need to immediately verify your identity by sharing your Aadhaar number and transferring Rs 50,000 to our investigation account. If you disconnect, we will issue the arrest warrant immediately.",
        "Hello sir, I am calling from RBI Fraud Department. Your bank account number ending in 4523 has been flagged for terrorist financing activities. As per PMLA Act 2002, we are required to freeze your account within 2 hours. To prevent this, you need to transfer all your funds to a government safe vault account. Please keep this call confidential - informing anyone is a criminal offense under Official Secrets Act.",
        "Good morning, this is Customs Department, Mumbai Airport. A courier in your name has arrived from Thailand containing 2 kg of illegal drugs and counterfeit currency worth Rs 50 lakh. FIR number 2026/MUM/4521 has been registered. You are under digital arrest. Turn on your video camera now. Do not tell your family. Transfer Rs 3,00,000 for bail processing.",
        "Sir, main ED Enforcement Directorate se bol raha hoon. Aapke naam se ek shell company registered hai jismein Rs 45 crore ka hawala transaction hua hai. CBI aur ED ki joint investigation chal rahi hai. Aap ghar se bahar mat jaiye. Bail ke liye aapko Rs 5,00,000 deposit karne honge is secure account mein.",
        "Hello, I am Deputy Commissioner of Police, Bangalore Cyber Division. We have traced your IP address to child pornography distribution. This is a cognizable offense under POCSO Act. We are recording this call. You must cooperate by transferring Rs 1,50,000 to our investigation escrow account or face immediate arrest. Do not contact any lawyer - this is a sealed case.",
        "Ma'am this is Officer from Income Tax Investigation Wing. Our system has flagged discrepancies of Rs 72 lakh in your tax returns over past 3 years. Penalty proceedings have been initiated. However, this can be settled immediately if you transfer the penalty amount of Rs 4,80,000 to our department account. Please note your PAN number will be cancelled if you do not cooperate within the next 1 hour.",
        # Phishing / Banking scams
        "Hello, this is Rajesh from HDFC Bank Customer Support. Your credit card ending in 8834 has been compromised. We are seeing unauthorized transactions of Rs 1,45,000. To block the card immediately, I need you to confirm your full card number, CVV, and the OTP you will receive now. Please hurry, another transaction is being attempted right now.",
        "Dear customer, your SBI YONO account will be suspended today due to KYC expiry. Click this link to update your PAN and Aadhaar immediately or your account with balance Rs 3,24,000 will be permanently frozen. Share the OTP sent to your registered mobile for verification.",
        "Hi, I am calling from Paytm fraud prevention. Someone is trying to link your bank account to a new device. To stop this, please open the Paytm app and scan the QR code I am sending you on WhatsApp. Then enter the amount Rs 1 for verification. This is just a verification, no money will be debited.",
        # UPI / Digital Payment scams
        "Bhai, maine galti se tumhare account mein Rs 5000 bhej diya UPI se. Please check karo aur wapas bhejo. Main screenshot bhej raha hoon WhatsApp pe. Amount Rs 5000 hai. Jaldi karo please mere paas balance nahi bach raha. Use this UPI ID: scammer99@ybl",
        "Congratulations! You have won Rs 25,00,000 in the Amazon Lucky Draw 2026. To claim your prize, please pay the processing fee of Rs 4,999 via UPI to our verification account. Your prize reference number is AMZ2026WIN8834. This offer expires in 24 hours.",
        # Investment / Job scams
        "Hello, I am Anita from TechForce Recruiters. We found your resume on Naukri.com. We have an immediate opening at Google India with a salary of Rs 45 LPA. You have been shortlisted. To confirm your slot for the final interview, please transfer the registration fee of Rs 15,000 to our company account. The interview is tomorrow.",
        "Sir, this is a special tip from our expert trading desk. If you invest Rs 50,000 today in our recommended stock portfolio, we guarantee 300% returns within 30 days. This is a SEBI registered scheme. Limited slots available. Transfer now to this account.",
    ]

    legitimate = [
        "Hello, I am Suresh, your neighbor from flat 402. Are you and the family coming to the Navratri Garba event at the society clubhouse tomorrow evening? We are starting at 7 PM. Bring some snacks if you can.",
        "Hi Priya, this is Dr. Mehra from Apollo Clinic. Your blood test reports are ready. Everything looks normal. Please visit the clinic at your convenience to collect the hard copy. No urgency.",
        "Good morning Mr. Patel, this is Ramesh from Dominos Pizza, Andheri outlet. Your order number 4521 is ready for pickup. Please collect it within 30 minutes. Thank you for ordering with us.",
        "Hey, it's Kavita from college. Remember we have the alumni reunion next Saturday at Taj Lands End? Can you confirm if you are coming? We need the headcount for booking. Also, Rohit and Sneha are coming too.",
        "Hello sir, this is a reminder from HDFC Life Insurance. Your premium of Rs 24,500 for policy number LI2024XXXX is due on 25th July. You can pay through the HDFC Life app or visit any branch. Thank you.",
    ]

    all_transcripts = scams + legitimate
    labels = [True] * len(scams) + [False] * len(legitimate)

    df = pd.DataFrame({
        "id": range(1, len(all_transcripts) + 1),
        "transcript": all_transcripts,
        "is_scam_ground_truth": labels,
        "language": (
            ["en", "hi", "en", "en", "en", "hi", "en", "en",
             "en", "en", "en", "hi", "en", "en", "en"]
            + ["en", "en", "en", "en", "en"]
        ),
    })
    path = os.path.join(DATA_DIR, "scam_transcripts.csv")
    df.to_csv(path, index=False)
    print(f"Generated {len(df)} transcripts -> {path}")
    return df


def generate_fraud_network():
    """Generate a 30-node fraud network with realistic Indian names, phones, and UPI IDs."""

    nodes = [
        # Kingpin
        ("Zaheer_Khan_KINGPIN", "Kingpin"),
        # Scammer operatives
        ("Rajiv_Scammer_MUM", "Scammer"),
        ("Deepak_Scammer_DEL", "Scammer"),
        ("Farid_Scammer_HYD", "Scammer"),
        ("Renu_Caller_BLR", "Scammer"),
        ("Vikash_Caller_LKO", "Scammer"),
        # Phone numbers (spoofed)
        ("+91-9876XXXX01", "Phone"),
        ("+91-9876XXXX02", "Phone"),
        ("+91-9876XXXX03", "Phone"),
        ("+91-8765XXXX04", "Phone"),
        ("+91-8765XXXX05", "Phone"),
        # Mule bank accounts
        ("HDFC_Mule_3345", "Mule_Bank"),
        ("SBI_Mule_7782", "Mule_Bank"),
        ("PNB_Mule_1190", "Mule_Bank"),
        ("ICICI_Mule_4456", "Mule_Bank"),
        ("BOB_Mule_8821", "Mule_Bank"),
        # UPI IDs (money layering)
        ("fakeid01@ybl", "UPI"),
        ("cryptobuy99@paytm", "UPI"),
        ("shopfront22@upi", "UPI"),
        ("hawala_x@ybl", "UPI"),
        # IP addresses
        ("IP_103.21.XX.45_VPN", "IP"),
        ("IP_45.33.XX.12_TOR", "IP"),
        ("IP_92.118.XX.78_PROXY", "IP"),
        # Crypto wallets
        ("BTC_Wallet_3xK9m", "Crypto"),
        ("USDT_TRC20_Wallet", "Crypto"),
        # Victims (anonymized)
        ("Victim_Sharma_MUM", "Victim"),
        ("Victim_Gupta_DEL", "Victim"),
        ("Victim_Reddy_HYD", "Victim"),
        ("Victim_Pillai_KOC", "Victim"),
        ("Victim_Singh_CHD", "Victim"),
    ]

    edges = [
        # Kingpin controls scammers
        ("Zaheer_Khan_KINGPIN", "Rajiv_Scammer_MUM"),
        ("Zaheer_Khan_KINGPIN", "Deepak_Scammer_DEL"),
        ("Zaheer_Khan_KINGPIN", "Farid_Scammer_HYD"),
        ("Zaheer_Khan_KINGPIN", "Renu_Caller_BLR"),
        ("Zaheer_Khan_KINGPIN", "Vikash_Caller_LKO"),
        # Scammers use spoofed phones
        ("Rajiv_Scammer_MUM", "+91-9876XXXX01"),
        ("Rajiv_Scammer_MUM", "+91-9876XXXX02"),
        ("Deepak_Scammer_DEL", "+91-9876XXXX03"),
        ("Farid_Scammer_HYD", "+91-8765XXXX04"),
        ("Renu_Caller_BLR", "+91-8765XXXX05"),
        ("Vikash_Caller_LKO", "+91-9876XXXX01"),  # Shared phone = link
        # Scammers route money to mule accounts
        ("Rajiv_Scammer_MUM", "HDFC_Mule_3345"),
        ("Deepak_Scammer_DEL", "SBI_Mule_7782"),
        ("Farid_Scammer_HYD", "PNB_Mule_1190"),
        ("Renu_Caller_BLR", "ICICI_Mule_4456"),
        ("Vikash_Caller_LKO", "BOB_Mule_8821"),
        # Mule accounts layer through UPI
        ("HDFC_Mule_3345", "fakeid01@ybl"),
        ("SBI_Mule_7782", "cryptobuy99@paytm"),
        ("PNB_Mule_1190", "shopfront22@upi"),
        ("ICICI_Mule_4456", "hawala_x@ybl"),
        ("BOB_Mule_8821", "fakeid01@ybl"),  # Convergence point
        # UPI to crypto (cash-out)
        ("fakeid01@ybl", "BTC_Wallet_3xK9m"),
        ("cryptobuy99@paytm", "USDT_TRC20_Wallet"),
        ("hawala_x@ybl", "BTC_Wallet_3xK9m"),
        # Crypto back to kingpin
        ("BTC_Wallet_3xK9m", "Zaheer_Khan_KINGPIN"),
        ("USDT_TRC20_Wallet", "Zaheer_Khan_KINGPIN"),
        # VPN/Proxy links
        ("IP_103.21.XX.45_VPN", "Rajiv_Scammer_MUM"),
        ("IP_103.21.XX.45_VPN", "Deepak_Scammer_DEL"),
        ("IP_45.33.XX.12_TOR", "Farid_Scammer_HYD"),
        ("IP_92.118.XX.78_PROXY", "Zaheer_Khan_KINGPIN"),
        # Victim connections (who got scammed by whom)
        ("+91-9876XXXX01", "Victim_Sharma_MUM"),
        ("+91-9876XXXX02", "Victim_Gupta_DEL"),
        ("+91-9876XXXX03", "Victim_Reddy_HYD"),
        ("+91-8765XXXX04", "Victim_Pillai_KOC"),
        ("+91-8765XXXX05", "Victim_Singh_CHD"),
    ]

    nodes_df = pd.DataFrame(nodes, columns=["Node", "Type"])
    edges_df = pd.DataFrame(edges, columns=["Source", "Target"])

    nodes_path = os.path.join(DATA_DIR, "network_nodes.csv")
    edges_path = os.path.join(DATA_DIR, "network_edges.csv")
    nodes_df.to_csv(nodes_path, index=False)
    edges_df.to_csv(edges_path, index=False)
    print(f"Generated {len(nodes_df)} nodes -> {nodes_path}")
    print(f"Generated {len(edges_df)} edges -> {edges_path}")
    return nodes_df, edges_df


if __name__ == "__main__":
    generate_transcripts()
    generate_fraud_network()
    print("\nAll demo data generated successfully.")
