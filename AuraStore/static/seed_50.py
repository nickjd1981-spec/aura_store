import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")

PRODUCTS_50 = [
    # --- Accessories (10) ---
    ("Vanguard Chronograph Watch", "Accessories", 6999, "https://images.unsplash.com/photo-1524805444758-089113d48a6d?auto=format&fit=crop&w=600&q=80", "Stainless steel chronograph with sapphire glass."),
    ("Titan Leather Strap Watch", "Accessories", 5499, "https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?auto=format&fit=crop&w=600&q=80", "Warm brown leather strap paired with a minimalist dial."),
    ("Noir Aviator Sunglasses", "Accessories", 2199, "https://images.unsplash.com/photo-1572635196237-14b3f281503f?auto=format&fit=crop&w=600&q=80", "Lightweight metal frame aviators with dark tint."),
    ("Solstice Round Shades", "Accessories", 1999, "https://images.unsplash.com/photo-1508296695146-257a814070b4?auto=format&fit=crop&w=600&q=80", "Vintage-inspired round frames with UV400 protection."),
    ("Apex Bifold Leather Wallet", "Accessories", 1499, "https://images.unsplash.com/photo-1627123424574-724758594e93?auto=format&fit=crop&w=600&q=80", "Slim RFID-blocking full-grain leather wallet."),
    ("Carbon Card Holder", "Accessories", 999, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80", "Minimal pocket card holder with quick-access slot."),
    ("Meridian Woven Belt", "Accessories", 1299, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80", "Durable braided everyday belt with matte buckle."),
    ("Sterling Link Bracelet", "Accessories", 1899, "https://images.unsplash.com/photo-1611591437281-460bfbe1220a?auto=format&fit=crop&w=600&q=80", "Brushed silver steel cuff bracelet for modern styling."),
    ("Horizon Classic Cap", "Accessories", 799, "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?auto=format&fit=crop&w=600&q=80", "Structured cotton twill cap in neutral matte black."),
    ("Nordic Automatic Watch", "Accessories", 8499, "https://images.unsplash.com/photo-1539874754764-5a96559165b0?auto=format&fit=crop&w=600&q=80", "Self-winding mechanical timepiece with exhibition back."),

    # --- Bags (10) ---
    ("Drift Canvas Weekender", "Bags", 4499, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80", "Spacious overnight duffel with reinforced leather handles."),
    ("Metro Slim Laptop Sleeve", "Bags", 1799, "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=600&q=80", "Padded 15-inch sleeve with water-repellent exterior."),
    ("Vertex Sling Crossbody", "Bags", 2299, "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?auto=format&fit=crop&w=600&q=80", "Compact everyday crossbody sling for phone and keys."),
    ("Summit Roll-Top Pack", "Bags", 4299, "https://images.unsplash.com/photo-1622560480605-d83c853bc5c3?auto=format&fit=crop&w=600&q=80", "Weatherproof roll-top commuter backpack with 26L capacity."),
    ("Atelier Structured Satchel", "Bags", 5899, "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=600&q=80", "Elegant structured shoulder bag with gold hardware."),
    ("Kuro Leather Briefcase", "Bags", 7299, "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=600&q=80", "Executive leather briefcase with detachable shoulder strap."),
    ("Terra Utility Tote", "Bags", 2999, "https://images.unsplash.com/photo-1594223274512-ad4803739b7c?auto=format&fit=crop&w=600&q=80", "Heavy-duty canvas tote with interior bottle pockets."),
    ("Aero Cabin Duffle", "Bags", 5199, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80", "Airline-approved carry-on duffle with shoe compartment."),
    ("Mini Pebble Pouch", "Bags", 1599, "https://images.unsplash.com/photo-1566150905458-1bf1fc113f0d?auto=format&fit=crop&w=600&q=80", "Soft pebbled organizer pouch for travel essentials."),
    ("Atlas Tech Organizer", "Bags", 1399, "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=600&q=80", "Zippered cable and charger case for clean travel."),

    # --- Audio (10) ---
    ("Nova Bluetooth Speaker", "Audio", 3499, "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=600&q=80", "360-degree portable wireless speaker with deep bass."),
    ("Echo Mini Soundbar", "Audio", 5999, "https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=600&q=80", "Compact desktop soundbar with Bluetooth 5.3."),
    ("Zenith ANC Headphones", "Audio", 8999, "https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=600&q=80", "Flagship active noise-cancelling over-ear headphones."),
    ("Studio Condenser Mic", "Audio", 4699, "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?auto=format&fit=crop&w=600&q=80", "USB plug-and-play microphone for podcasts and calls."),
    ("Sonic Sport Earbuds", "Audio", 2799, "https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?auto=format&fit=crop&w=600&q=80", "Sweatproof IPX7 earbuds with secure ear hooks."),
    ("Vinyl Classic Turntable", "Audio", 11999, "https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=600&q=80", "Belt-drive record player with built-in stereo speakers."),
    ("Halo Neckband Earphones", "Audio", 1899, "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?auto=format&fit=crop&w=600&q=80", "Lightweight magnetic neckband with 24h playback."),
    ("Bassline Wired IEMs", "Audio", 1499, "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=600&q=80", "Crisp balanced studio monitor earphones."),
    ("Aura Pocket Speaker", "Audio", 1599, "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=600&q=80", "Ultra-portable clip-on speaker for outdoor trips."),
    ("Prism Gaming Headset", "Audio", 3999, "https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=600&q=80", "Low-latency wireless headset with detachable mic."),

    # --- Apparel (10) ---
    ("Essential Heavyweight Tee", "Apparel", 999, "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=600&q=80", "240 GSM combed cotton boxy-fit t-shirt."),
    ("Urban Bomber Jacket", "Apparel", 3899, "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=600&q=80", "Matte nylon windproof bomber with ribbed cuffs."),
    ("Vertex Running Sneakers", "Apparel", 4999, "https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=600&q=80", "Responsive foam runners with breathable mesh upper."),
    ("Slate Slim Chinos", "Apparel", 2299, "https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?auto=format&fit=crop&w=600&q=80", "Stretch-twill tailored chinos for work or weekend."),
    ("Loom Linen Overshirt", "Apparel", 2599, "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?auto=format&fit=crop&w=600&q=80", "Breathable European linen button-down overshirt."),
    ("Shadow Crewneck Sweatshirt", "Apparel", 1999, "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=600&q=80", "Soft fleece-lined crewneck in matte charcoal."),
    ("Stride Leather Loafers", "Apparel", 4299, "https://images.unsplash.com/photo-1533867617858-e7b97e060509?auto=format&fit=crop&w=600&q=80", "Classic slip-on loafers with cushioned insole."),
    ("Alpine Puffer Vest", "Apparel", 2799, "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=600&q=80", "Lightweight insulated vest for layered comfort."),
    ("Noir Knit Polo", "Apparel", 1799, "https://images.unsplash.com/photo-1586363104862-3a5e2ab60d99?auto=format&fit=crop&w=600&q=80", "Fine-gauge textured knit polo with open collar."),
    ("Core Fleece Joggers", "Apparel", 1699, "https://images.unsplash.com/photo-1552902865-b72c031ac5ea?auto=format&fit=crop&w=600&q=80", "Tapered athletic joggers with zippered side pockets."),

    # --- Home (10) ---
    ("Matte Ceramic Pour-Over", "Home", 1299, "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=600&q=80", "Minimalist ceramic coffee dripper for morning brews."),
    ("Amber Soy Scented Candle", "Home", 799, "https://images.unsplash.com/photo-1603006905003-be475563bc59?auto=format&fit=crop&w=600&q=80", "Hand-poured cedarwood and vanilla soy wax candle."),
    ("Nordic Wall Clock", "Home", 1999, "https://images.unsplash.com/photo-1563861826100-9cb868fdbe1c?auto=format&fit=crop&w=600&q=80", "Silent sweep matte black minimalist wall clock."),
    ("Insulated Steel Tumbler", "Home", 1099, "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=600&q=80", "Double-wall vacuum flask keeps drinks cold 24h."),
    ("Minimal Walnut Desk Tray", "Home", 1499, "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=600&q=80", "Carved wood valet tray for watches, keys, and pens."),
    ("Fluted Glass Vase", "Home", 1199, "https://images.unsplash.com/photo-1581783342308-f792dbdd27c5?auto=format&fit=crop&w=600&q=80", "Ribbed smoked glass centerpiece vase for stems."),
    ("Woven Linen Cushion", "Home", 899, "https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?auto=format&fit=crop&w=600&q=80", "Textured neutral throw pillow cover with hidden zip."),
    ("Arc Floor Lamp", "Home", 4499, "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?auto=format&fit=crop&w=600&q=80", "Sleek arched standing lamp with warm LED bulb."),
    ("Stoneware Espresso Cups", "Home", 1399, "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=600&q=80", "Set of 4 speckled matte stoneware espresso mugs."),
    ("Bamboo Monitor Stand", "Home", 2199, "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=600&q=80", "Ergonomic desk riser with built-in keyboard storage."),
]

def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO products (name, category, price, image_url, description) VALUES (?, ?, ?, ?, ?)",
        PRODUCTS_50,
    )
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    conn.close()
    print(f"Added 50 products! Total products in store.db: {total}")

if __name__ == "__main__":
    seed()