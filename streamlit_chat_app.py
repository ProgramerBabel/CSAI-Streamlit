# Import library yang dibutuhkan
import streamlit as st          # framework web app
import pandas as pd             # untuk manipulasi data (menu)
import re                       # untuk regex dalam parsing pesanan
import google.generativeai as genai # SDK Gemini dari Google
import os                       # Penting: untuk membaca environment variables

# --- Konfigurasi API Key Gemini ---
# Ambil API key dari environment variables (karena dijalankan sebagai subprocess)
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# Inisialisasi model Gemini
# Menggunakan 'gemini-1.0-pro' karena 'gemini-pro' atau 'gemini-1.5-flash' mungkin tidak tersedia atau tidak support 'generateContent'
gemini_model = genai.GenerativeModel('gemini-2.5-flash')

# --- Inisialisasi Session State ---
# Digunakan untuk menyimpan riwayat chat dan status pesanan
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'ordered_items' not in st.session_state:
    st.session_state.ordered_items = {}
if 'awaiting_confirmation' not in st.session_state:
    st.session_state.awaiting_confirmation = False

# --- Fungsi untuk Memuat Data Menu ---
def load_menu():
    menu_data = [
        {
            "id":1,
            "nama":"Nasi Goreng Spesial",
            "kategori":"Makanan",
            "harga":25000,
            "stok":100,
            "deskripsi":"Nasi goreng lezat dengan ayam suwir, telur mata sapi, dan kerupuk renyah."
        },
        {
            "id":2,
            "nama":"Mie Goreng",
            "kategori":"Makanan",
            "harga":22000,
            "stok":90,
            "deskripsi":"Mie kuning yang digoreng dengan bumbu rempah khas, sayuran, dan bakso."
        },
        {
            "id":3,
            "nama":"Ayam Bakar",
            "kategori":"Makanan",
            "harga":30000,
            "stok":70,
            "deskripsi":"Ayam pilihan dibakar dengan bumbu manis gurih, disajikan dengan sambal terasi."
        },
        {
            "id":4,
            "nama":"Ayam Penyet",
            "kategori":"Makanan",
            "harga":28000,
            "stok":80,
            "deskripsi":"Ayam goreng yang dipenyet dengan sambal bawang pedas, lengkap dengan lalapan."
        },
        {
            "id":5,
            "nama":"Bebek Goreng",
            "kategori":"Makanan",
            "harga":35000,
            "stok":60,
            "deskripsi":"Bebek gurih digoreng kering, disajikan dengan dua jenis sambal dan nasi hangat."
        },
        {
            "id":6,
            "nama":"Soto Ayam",
            "kategori":"Makanan",
            "harga":20000,
            "stok":110,
            "deskripsi":"Sup ayam berkuah kuning bening dengan suwiran ayam, soun, telur, dan keripik kentang."
        },
        {
            "id":7,
            "nama":"Es Teh",
            "kategori":"Minuman",
            "harga":7000,
            "stok":200,
            "deskripsi":"Teh hitam dingin yang menyegarkan."
        },
        {
            "id":8,
            "nama":"Es Jeruk",
            "kategori":"Minuman",
            "harga":10000,
            "stok":150,
            "deskripsi":"Perasan jeruk segar dengan es batu."
        },
        {
            "id":9,
            "nama":"Kopi Hitam",
            "kategori":"Minuman",
            "harga":8000,
            "stok":120,
            "deskripsi":"Kopi hitam murni tanpa gula (bisa request gula terpisah)."
        },
        {
            "id":10,
            "nama":"Teh Hangat",
            "kategori":"Minuman",
            "harga":6000,
            "stok":180,
            "deskripsi":"Teh hitam hangat yang menenangkan."
        },
        {
            "id":11,
            "nama":"Jus Alpukat",
            "kategori":"Minuman",
            "harga":15000,
            "stok":75,
            "deskripsi":"Jus alpukat creamy dengan sedikit susu kental manis coklat."
        },
        {
            "id":12,
            "nama":"Kentang Goreng",
            "kategori":"Cemilan",
            "harga":12000,
            "stok":95,
            "deskripsi":"Kentang potong tipis digoreng renyah, disajikan dengan saus sambal."
        },
        {
            "id":13,
            "nama":"Pisang Goreng",
            "kategori":"Cemilan",
            "harga":10000,
            "stok":85,
            "deskripsi":"Pisang raja yang digoreng krispi, taburan gula aren."
        },
        {
            "id":14,
            "nama":"Tahu Crispy",
            "kategori":"Cemilan",
            "harga":9000,
            "stok":110,
            "deskripsi":"Tahu pong digoreng renyah, disajikan dengan bubuk bumbu pilihan."
        }
    ]
    return pd.DataFrame(menu_data)

# --- Fungsi untuk Menampilkan Sidebar ---
def show_sidebar(menu_df):
    with st.sidebar:
        st.markdown("""
            <style>
            .sidebar .sidebar-content {
                background-color: #A7D7C5; /* Warna hijau */
            }
            .reportview-container .main .block-container{
                max-width: 1000px;
                padding-top: 2rem;
                padding-right: 1rem;
                padding-left: 1rem;
                padding-bottom: 2rem;
            }
            h1 { color: #FF7F50; } /* Orange */
            h2 { color: #3CB371; } /* Medium Sea Green */
            h3 { color: #4682B4; } /* Steel Blue */
            .stButton>button { background-color: #FF7F50; color: white; border-radius: 5px; }
            .stButton>button:hover { background-color: #E6673F; }
            </style>
            """, unsafe_allow_html=True)

        st.header("🍽️ Rumah Makan Enak")
        st.markdown("---")
        st.subheader("## Daftar Menu")

        # Tampilkan menu berdasarkan kategori
        for kategori in menu_df['kategori'].unique():
            st.markdown(f"**### {kategori}**")
            for _, item in menu_df[menu_df['kategori'] == kategori].iterrows():
                st.write(f"- {item['nama']} (Rp{item['harga']:,.0f})")

        st.markdown("---")
        st.subheader("**Jam Operasional**")
        st.write("08.00 - 22.00")
        st.subheader("**Nomor WhatsApp**")
        st.write("0812-3456-7890")
        st.subheader("**Alamat**")
        st.write("Jl. Contoh No.123")

# --- Fungsi untuk Menghitung Pesanan ---
def calculate_order(user_query, menu_df):
    parsed_items = {}
    total_price = 0
    order_summary_lines = []

    # Regex untuk mencari kuantitas dan nama item (misal: '2 nasi goreng', '1 es teh')
    # Pola: (angka) (nama item) atau (nama item)
    matches = re.findall(r'(\d+)\s*([a-zA-Z\s]+(?:Spesial|Goreng|Bakar|Penyet|Hangat|Hitam|Alpukat|Crispy)?)', user_query, re.IGNORECASE)

    if not matches:
        # Coba pola tanpa angka jika user hanya menyebut nama item tanpa jumlah
        # Ini akan mengasumsikan jumlah 1 jika tidak ada angka
        for _, item in menu_df.iterrows():
            if item['nama'].lower() in user_query.lower():
                matches.append(('1', item['nama']))
                break # Ambil yang pertama saja jika tanpa angka

    for match in matches:
        qty_str = match[0].strip() # Kuantitas
        item_name_raw = match[1].strip() # Nama item yang ditemukan

        try:
            qty = int(qty_str)
        except ValueError:
            qty = 1 # Default ke 1 jika tidak ada angka atau tidak valid

        found_item = None
        # Cari item di menu_df yang namanya paling mirip
        for _, menu_item in menu_df.iterrows():
            if item_name_raw.lower() in menu_item['nama'].lower() or \
               menu_item['nama'].lower() in item_name_raw.lower():
                found_item = menu_item # found_item is a Series (a row)
                break

        if found_item is not None: # FIX: Changed 'if found_item:' to 'if found_item is not None:'
            parsed_items[found_item['nama']] = parsed_items.get(found_item['nama'], 0) + qty
            total_price += found_item['harga'] * qty
            order_summary_lines.append(f"{qty} x {found_item['nama']}")

    return "\n".join(order_summary_lines), total_price, parsed_items

# --- Fungsi Utama Aplikasi Streamlit ---
def main():
    # Konfigurasi halaman Streamlit
    st.set_page_config(
        page_title="CSAIBOT Rumah Makan Enak",
        page_icon="🍽️",
        layout="centered",
        initial_sidebar_state="expanded"
    )

    # Memuat data menu
    menu_df = load_menu()

    # Menampilkan sidebar
    show_sidebar(menu_df)

    # --- Halaman Utama ---
    st.title("🍽️ AI Customer Service Rumah Makan Enak")
    st.markdown("### \"Silakan tanyakan menu atau lakukan pemesanan.\"")
    st.markdown("---")

    # Tombol Hapus Chat
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Hapus Chat"): # Menggunakan emoji agar menarik
            st.session_state.chat_history = []
            st.session_state.ordered_items = {}
            st.session_state.awaiting_confirmation = False
            st.rerun() # Refresh aplikasi setelah menghapus chat
    with col2:
        if st.button("📋 Lihat Semua Menu"): # Menggunakan emoji
            st.markdown("## Daftar Menu Lengkap")
            st.dataframe(menu_df.drop(columns=['id', 'stok'])) # Tampilkan semua menu kecuali ID dan Stok

    st.markdown("---")

    # Tampilkan riwayat chat
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Input chat dari user
    if prompt := st.chat_input("Ketik pesan Anda..."):
        # Tambahkan pesan user ke riwayat chat
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        response_text = "Maaf, saya hanya dapat membantu mengenai menu dan pemesanan Rumah Makan Enak."

        # --- Logika Pemrosesan Pesan ---
        # 1. Cek konfirmasi pesanan jika sedang menunggu konfirmasi
        if st.session_state.awaiting_confirmation:
            if prompt.lower() in ["ya", "betul", "benar", "ok"]:
                response_text = "Terima kasih. Pesanan Anda sedang diproses. Mohon tunggu sebentar ya! ✨"
                st.session_state.awaiting_confirmation = False
                st.session_state.ordered_items = {} # Clear pending order
            elif prompt.lower() in ["tidak", "batal", "salah", "ganti"]:
                response_text = "Baik, pesanan dibatalkan. Ada yang bisa saya bantu lagi? 😔"
                st.session_state.awaiting_confirmation = False
                st.session_state.ordered_items = {} # Clear pending order
            else:
                response_text = "Maaf, saya belum mengerti. Apakah pesanan Anda sudah benar? (Jawab: Ya/Tidak)"
        # 2. Cek intent pemesanan
        elif any(word in prompt.lower() for word in ["pesan", "mau", "order", "beli"]):
            order_summary, total_price, parsed_items = calculate_order(prompt, menu_df)
            if parsed_items:
                st.session_state.ordered_items = parsed_items
                st.session_state.awaiting_confirmation = True
                response_text = f"**Pesanan Anda:**\n\n{order_summary}\n\n**Total: Rp{total_price:,.0f}**\n\nApakah pesanan sudah benar? (Ya/Tidak)"
            else:
                response_text = "Maaf, saya tidak dapat memahami pesanan Anda. Bisakah Anda mengulanginya dengan lebih jelas? Misalnya: 'Saya mau 2 nasi goreng dan 1 es teh'."
        # 3. Cek pertanyaan spesifik tentang rumah makan atau menu
        elif any(word in prompt.lower() for word in ["menu", "harga", "deskripsi", "rekomendasi", "pedas", "favorit", "stok", "jam buka", "alamat", "pemesanan"]):
            # Prepare chat history for Gemini to provide context
            gemini_chat_history = []
            for msg in st.session_state.chat_history[:-1]: # Exclude current user message
                gemini_chat_history.append({"role": msg["role"], "parts": [msg["content"]]})

            # Add a system instruction or context to the prompt for Gemini
            # This helps Gemini stay within the context of the restaurant
            context_prompt = f"Berikut adalah informasi Rumah Makan Enak: {menu_df.to_dict('records')}\nJam Operasional: 08.00 - 22.00, Alamat: Jl. Contoh No.123, WhatsApp: 0812-3456-7890.\n\n{prompt}\n\n(Berikan jawaban singkat dan relevan untuk Rumah Makan Enak. Jika pertanyaan di luar konteks, jawab: 'Maaf, saya hanya dapat membantu mengenai menu dan pemesanan Rumah Makan Enak.')"

            try:
                chat_session = gemini_model.start_chat(history=gemini_chat_history)
                response = chat_session.send_message(context_prompt)
                response_text = response.text
            except Exception as e:
                st.error(f"Terjadi kesalahan dengan AI: {e}")
                response_text = "Maaf, terjadi masalah saat menghubungi AI. Silakan coba lagi nanti."
        # 4. Jika pertanyaan di luar konteks yang diizinkan
        else:
            response_text = "Maaf, saya hanya dapat membantu mengenai menu dan pemesanan Rumah Makan Enak. Silakan tanyakan hal-hal terkait menu, harga, lokasi, atau pemesanan. 😊"

        # Tambahkan respons AI ke riwayat chat
        st.session_state.chat_history.append({"role": "assistant", "content": response_text})
        with st.chat_message("assistant"):
            st.markdown(response_text)

# Memastikan aplikasi berjalan jika file ini dieksekusi langsung
if __name__ == '__main__':
    main()
