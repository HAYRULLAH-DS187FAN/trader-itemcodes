import streamlit as st

# Sayfa ayarları
st.set_page_config(
    page_title="Minecraft Komut Oluşturucu",
    page_icon="⛏️",
    layout="wide"
)

st.title("⛏️ Minecraft Java Komut Oluşturucu")
st.write("Yayın akışlarında veya arkadaşlarınla oynarken kullanabileceğin, OP eşyalar ve özel köylüler üreten araç!")

# Sürüm Seçimi (Minecraft 1.20.5 ile veri formatları tamamen değişti)
version = st.sidebar.selectbox(
    "Minecraft Sürümü",
    ["Modern (1.20.5 ve Üzeri)", "Klasik (1.20.4 ve Altı)"]
)

tab1, tab2 = st.tabs(["⚔️ Olağanüstü Eşya (/give)", "🧑‍🌾 Özel Ticaret Köylüsü"])

# --- TAB 1: /GIVE KOMUTU ---
with tab1:
    st.header("Sınırları Zorlayan Eşya Oluşturucu")
    st.write("İstediğin eşyaya normalde ulaşılamayacak (örn. 10000 seviye Keskinlik) büyüler ekle!")

    col1, col2 = st.columns(2)
    
    with col1:
        item_id = st.text_input("Eşya ID (Örn: netherite_sword)", value="netherite_sword").strip().lower()
        if not item_id.startswith("minecraft:"):
            full_item_id = f"minecraft:{item_id}"
        else:
            full_item_id = item_id
            
        amount = st.number_input("Miktar", min_value=1, max_value=64, value=1)
        
        # Büyü Ekleme Alanı
        st.subheader("Büyüler")
        enchantments_list = {
            "Sharpness (Keskinlik)": "sharpness",
            "Smite (Darbe)": "smite",
            "Knockback (Geri Tepme)": "knockback",
            "Fire Aspect (Alev Çehresi)": "fire_aspect",
            "Looting (Ganimet)": "looting",
            "Efficiency (Verimlilik)": "efficiency",
            "Unbreaking (Kırılmazlık)": "unbreaking",
            "Mending (Tamir)": "mending",
            "Protection (Coruma)": "protection",
            "Feather Falling (Tüy Düşüşü)": "feather_falling",
            "Power (Güç)": "power",
            "Punch (Yumruk)": "punch",
            "Infinity (Sonsuzluk)": "infinity"
        }
        
        selected_enchants = st.multiselect("Büyüleri Seç", list(enchantments_list.keys()))
        ench_levels = {}
        for ench in selected_enchants:
            # Sınırı 255.000'e çektik, başlangıç değerini de 1000 yaptık ki hakkını versin!
            ench_levels[enchantments_list[ench]] = st.number_input(
                f"{ench} Seviyesi", min_value=1, max_value=32767, value=1000, key=f"ench_{ench}"
            )

    with col2:
        st.subheader("Oluşturulan Komut")
        
        # Komut üretme mantığı
        if version == "Modern (1.20.5 ve Üzeri)":
            if ench_levels:
                ench_parts = ", ".join([f'"{f"minecraft:{k}" if ":" not in k else k}":{v}' for k, v in ench_levels.items()])
                command = f'/give @p {full_item_id}[enchantments={{levels:{{{ench_parts}}}}}] {amount}'
            else:
                command = f'/give @p {full_item_id} {amount}'
        else:
            # Klasik Sürüm
            if ench_levels:
                # Klasik sürümlerde (1.20.4 ve altı) "s" (short) tipi yerine düz sayı yazmak yüksek seviyelerde taşmayı önleyebilir
                ench_parts = ", ".join([f'{{id:"minecraft:{k}",lvl:{v}}}' for k, v in ench_levels.items()])
                command = f'/give @p {full_item_id}{{Enchantments:[{ench_parts}]}} {amount}'
            else:
                command = f'/give @p {full_item_id} {amount}'
                
        st.code(command, language="bash")
        st.info("Büyük seviyeli büyülerde oyunun çökmemesi veya kasmaması için güvenli sınırları aşarken dikkatli olmanı öneririm!")


# --- TAB 2: ÖZEL KÖYLÜ ---
with tab2:
    st.header("Özel Ticaret Köylüsü (/summon)")
    st.write("Belirlediğin eşyaları alıp satan, ölümsüz veya hareket etmeyen özel köylüler yarat!")

    col_k1, col_k2 = st.columns(2)
    
    with col_k1:
        profession = st.selectbox(
            "Köylü Mesleği",
            ["weaponsmith", "armorer", "fletcher", "librarian", "cleric", "farmer", "toolsmith"]
        )
        
        st.subheader("Takas Ayarı")
        st.write("Köylünün ne alıp ne vereceğini seç:")
        
        buy_item = st.text_input("Köylünün İstediği Eşya (Örn: emerald)", value="emerald").strip().lower()
        buy_count = st.number_input("İstenen Eşya Sayısı", min_value=1, max_value=64, value=10, key="buy_c")
        
        sell_item = st.text_input("Köylünün Satacağı Eşya (Örn: diamond_sword)", value="diamond_sword").strip().lower()
        sell_count = st.number_input("Satılan Eşya Sayısı", min_value=1, max_value=64, value=1, key="sell_c")
        
        st.subheader("Köylü Özellikleri")
        no_ai = st.checkbox("Hareket Etmesin (NoAI)", value=True)
        silent = st.checkbox("Sessiz Olsun (Silent)", value=False)
        invulnerable = st.checkbox("Ölümsüz Olsun (Invulnerable)", value=True)

    with col_k2:
        st.subheader("Oluşturulan Summon Komutu")
        
        # NBT etiketlerini hazırlayalım
        nbt_parts = []
        if no_ai:
            nbt_parts.append("NoAI:1b")
        if silent:
            nbt_parts.append("Silent:1b")
        if invulnerable:
            nbt_parts.append("Invulnerable:1b")
            
        nbt_parts.append(f'VillagerData:{{profession:"minecraft:{profession}",level:5,type:"minecraft:plains"}}')
        
        # Eşya ID düzeltmeleri
        b_id = f"minecraft:{buy_item}" if not buy_item.startswith("minecraft:") else buy_item
        s_id = f"minecraft:{sell_item}" if not sell_item.startswith("minecraft:") else sell_item
        
        if version == "Modern (1.20.5 ve Üzeri)":
            offers = f'Offers:{{Recipes:[{{buy:{{id:"{b_id}",count:{buy_count}}},sell:{{id:"{s_id}",count:{sell_count}}},maxUses:9999999}}]}}'
        else:
            offers = f'Offers:{{Recipes:[{{buy:{{id:"{b_id}",Count:{buy_count}b}},sell:{{id:"{s_id}",Count:{sell_count}b}},maxUses:9999999}}]}}'
            
        nbt_parts.append(offers)
        
        full_nbt = "{" + ",".join(nbt_parts) + "}"
        summon_command = f"/summon villager ~ ~ ~ {full_nbt}"
        
        st.code(summon_command, language="bash")
        st.info("Bu komut çok uzun olduğu için Minecraft chat limitine takılabilir. Komut Bloğu (Command Block) kullanmanı öneririm.")
